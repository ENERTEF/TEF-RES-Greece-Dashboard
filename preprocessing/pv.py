import pandas as pd
import numpy as np
from pathlib import Path
import warnings
import re
warnings.filterwarnings('ignore')


class PVDataProcessor:
    """Process photovoltaic system data with proper cumulative energy handling."""
    
    def __init__(self, config):
        self.config = config
        
    def parse_csv_with_semicolon(self, file_path):
        """Parse CSV files that use semicolon as delimiter and comma as decimal separator."""
        try:
            # Track skipped lines
            skipped_lines = []
            
            def bad_line_handler(bad_line):
                skipped_lines.append(bad_line)
                return None  # Skip the line
            
            # Use on_bad_lines callback to track and skip malformed rows
            df = pd.read_csv(
                file_path, 
                sep=';', 
                decimal=',', 
                on_bad_lines=bad_line_handler,
                engine='python'
            )
            
            if skipped_lines:
                print(f"     - Skipped {len(skipped_lines)} malformed line(s)")
            
            return df
        except Exception as e:
            print(f"     - Error reading {file_path.name}: {e}")
            return None
    
    def extract_inverter_id(self, filename):
        """Extract inverter ID from filename."""
        match = re.search(r'Inverter[_\s]+(\d+(?:&\d+)?)', filename, re.IGNORECASE)
        if match:
            return match.group(1)
        return None
    
    def parse_column_name(self, col_name):
        """Parse complex column names to extract metric names."""
        col_lower = col_name.lower()
        
        # Common metric patterns
        metrics = {
            'energy_ac': ['energy_ac', 'energy ac'],
            'energy_dc': ['energy_dc', 'energy dc'],
            'ac_power': ['ac_power', 'power ac', 'pac'],
            'dc_power': ['dc_power', 'power dc', 'pdc'],
            'ac_current': ['ac_current', 'current ac', 'iac'],
            'dc_current': ['dc_current', 'current dc', 'idc'],
            'ac_voltage': ['ac_voltage', 'voltage ac', 'vac'],
            'dc_voltage': ['dc_voltage', 'voltage dc', 'vdc'],
            'efficiency': ['efficiency', 'eff'],
            'power_factor': ['power_factor', 'cos phi'],
            'frequency': ['frequency', 'freq'],
            'temperature': ['temperature', 'temp'],
            'irradiance': ['irradiance', 'ghi', 'global_horizontal'],
            'windspeed': ['windspeed', 'wind speed', 'wind_speed'],
            'humidity': ['humidity', 'relative_humidity'],
            'soiling_ratio': ['soiling_ratio', 'soiling ratio'],
        }
        
        for metric_name, patterns in metrics.items():
            if any(pattern in col_lower for pattern in patterns):
                return metric_name
        
        return col_name.lower().replace(' ', '_').replace(':', '_').replace('(', '').replace(')', '')
    
    def calculate_incremental_energy(self, df, inverter_id):
        """
        Convert cumulative energy_ac (Wh) to incremental energy per 15-min interval.
        
        CRITICAL: energy_ac is cumulative - always increasing meter readings.
        This converts to incremental energy by taking differences.
        
        Special handling:
        1. Time gaps > 2 hours → Treat next row as first measurement (drop)
        2. Previous row = 0 or NaN → First measurement (drop)
        3. Negative diffs → Counter reset (drop)
        4. energy_ac = 0 but other sensors active → Inverter off (keep as 0)
        
        Similar to Wind processing but for PV inverters.
        """
        if 'energy_ac' not in df.columns:
            return df
        
        print(f"     - Converting cumulative energy_ac to incremental for inverter {inverter_id}")
        
        df = df.sort_values('timestamp')
        initial_rows = len(df)
        
        # Detect time gaps
        df['prev_timestamp'] = df['timestamp'].shift(1)
        df['time_gap_hours'] = (df['timestamp'] - df['prev_timestamp']).dt.total_seconds() / 3600
        
        # Flag rows after large time gaps (> 2 hours = missing data periods)
        df['after_gap'] = df['time_gap_hours'] > 2
        gap_count = df['after_gap'].sum()
        
        if gap_count > 0:
            print(f"       - Detected {gap_count:,} rows after time gaps (> 2 hours)")
        
        # Calculate raw difference
        df['energy_ac_diff'] = df['energy_ac'].diff()
        df['prev_energy_ac'] = df['energy_ac'].shift(1)
        
        # Create new incremental energy column based on conditions:
        # - If after time gap → NaN (can't calculate across missing periods)
        # - If current = 0 → 0 (inverter off but sensors working)
        # - If previous = 0 or NaN → NaN (first measurement)
        # - If diff < 0 → NaN (counter reset)
        # - Otherwise → use diff
        df['energy_ac_incremental'] = np.where(
            df['after_gap'],
            np.nan,  # After time gap
            np.where(
                df['energy_ac'] == 0,
                0.0,  # Inverter off (but sensors still recording)
                np.where(
                    (df['prev_energy_ac'].isna()) | (df['prev_energy_ac'] == 0),
                    np.nan,  # First measurement or after zero
                    np.where(
                        df['energy_ac_diff'] < 0,
                        np.nan,  # Counter reset
                        df['energy_ac_diff']  # Valid incremental energy
                    )
                )
            )
        )
        
        # Replace the cumulative column with incremental values
        df['energy_ac'] = df['energy_ac_incremental']
        
        # Clean up temporary columns
        df = df.drop(['energy_ac_diff', 'energy_ac_incremental', 'prev_energy_ac', 
                      'prev_timestamp', 'time_gap_hours', 'after_gap'], axis=1)
        
        # Report on data quality
        if 'energy_ac' in df.columns:
            null_count = df['energy_ac'].isna().sum()
            zero_count = (df['energy_ac'] == 0).sum()
            valid_count = ((df['energy_ac'] > 0) & df['energy_ac'].notna()).sum()
            
            print(f"       - Energy breakdown:")
            print(f"         - Valid measurements: {valid_count:,}")
            print(f"         - Zero values (off): {zero_count:,}")
            print(f"         - Dropped (first/reset/gap): {null_count:,}")
            
            # Drop rows with NaN energy
            df = df.dropna(subset=['energy_ac'])
        
        final_rows = len(df)
        retained_pct = (final_rows / initial_rows * 100) if initial_rows > 0 else 0
        dropped_total = initial_rows - final_rows
        
        print(f"       - Result: {final_rows:,} records ({retained_pct:.1f}% retained)")
        if dropped_total > 0:
            print(f"       - Dropped: {dropped_total:,} records")
        
        return df
    
    # ============================================================================
    # INVERTER PROCESSING
    # ============================================================================
    
    def load_and_save_inverter_files(self):
        """Load inverter files and save each inverter separately at 15-min resolution."""
        source_path = Path(self.config['source_dir'])
        pattern = self.config['inverter_pattern']
        
        # Create output directory for 15-min resolution
        output_15min = Path(self.config['output_dir']) / self.config['15min_dirname']
        output_15min.mkdir(parents=True, exist_ok=True)
        
        files = list(source_path.rglob(pattern))
        
        if not files:
            print(f"  No inverter files found")
            return False
        
        print(f"\n- Found {len(files)} inverter file(s)")
        print(f"- Saving to: {output_15min}")
        print(f"- NOTE: energy_ac is cumulative → converting to incremental")
        
        for file_path in sorted(files):
            inverter_id = self.extract_inverter_id(file_path.name)
            if not inverter_id:
                continue
            
            source_folder = file_path.parent.name
            print(f"\n   {source_folder}/{file_path.name} (ID: {inverter_id})")
            
            df = self.parse_csv_with_semicolon(file_path)
            if df is None:
                continue
            
            # Parse timestamp
            timestamp_col = [col for col in df.columns if 'date' in col.lower() and 'time' in col.lower()]
            if not timestamp_col:
                continue
            
            timestamp_col = timestamp_col[0]
            df['timestamp'] = pd.to_datetime(df[timestamp_col], errors='coerce')
            df = df.dropna(subset=['timestamp'])
            
            # Process each inverter
            if '&' in inverter_id:
                for inv_id in inverter_id.split('&'):
                    output_file = output_15min / f'inverter_{inv_id.zfill(2)}.csv'
                    self._save_individual_inverter(df, inv_id, source_folder, timestamp_col, output_file)
            else:
                output_file = output_15min / f'inverter_{inverter_id.zfill(2)}.csv'
                self._save_individual_inverter(df, inverter_id, source_folder, timestamp_col, output_file)
        
        return True
    
    def _save_individual_inverter(self, df, inverter_id, source_folder, timestamp_col, output_file):
        """Extract and save data for a single inverter with cumulative energy conversion."""
        inv_df = pd.DataFrame()
        inv_df['timestamp'] = df['timestamp']
        inv_df['source_folder'] = source_folder
        
        # Find columns
        inv_prefix = f"1.01.{inverter_id.zfill(2)}"
        for col in df.columns:
            if inv_prefix in col or (col != timestamp_col and 'inverter:' in col.lower()):
                metric_name = self.parse_column_name(col)
                if metric_name and metric_name != col.lower():
                    inv_df[metric_name] = pd.to_numeric(df[col], errors='coerce')
        
        if len(inv_df.columns) > 2:
            # Append to existing file if multiple time periods
            if output_file.exists():
                existing = pd.read_csv(output_file, parse_dates=['timestamp'])
                inv_df = pd.concat([existing, inv_df], ignore_index=True)
                inv_df = inv_df.drop_duplicates(subset=['timestamp'], keep='last')
                inv_df = inv_df.sort_values('timestamp')
            
            # CRITICAL: Convert cumulative energy_ac to incremental
            inv_df = self.calculate_incremental_energy(inv_df, inverter_id)
            
            inv_df.to_csv(output_file, index=False)
            print(f"     → {output_file.name}: {len(inv_df):,} records")
    
    def aggregate_inverters_to_hourly(self):
        """Aggregate inverter files to hourly resolution - saves per inverter."""
        print("\n" + "─"*40)
        print("AGGREGATING INVERTERS TO HOURLY")
        print("─"*40)
        
        input_dir = Path(self.config['output_dir']) / self.config['15min_dirname']
        output_dir = Path(self.config['output_dir']) / self.config['hourly_dirname']
        output_dir.mkdir(parents=True, exist_ok=True)
        
        inverter_files = sorted(input_dir.glob('inverter_*.csv'))
        if not inverter_files:
            return None
        
        total_records = 0
        
        for inv_file in inverter_files:
            print(f"  Processing {inv_file.name}...")
            df = pd.read_csv(inv_file, parse_dates=['timestamp'])
            df['hour'] = df['timestamp'].dt.floor('H')
            
            agg_dict = self._get_aggregation_rules(df)
            if agg_dict:
                hourly = df.groupby('hour').agg(agg_dict).reset_index()
                hourly = hourly.rename(columns={'hour': 'timestamp'})
                hourly.columns = ['_'.join(col).strip('_') if isinstance(col, tuple) else col 
                                 for col in hourly.columns.values]
                
                # Save individual inverter file
                output_file = output_dir / inv_file.name
                hourly.to_csv(output_file, index=False)
                total_records += len(hourly)
                print(f"    → {output_file.name}: {len(hourly):,} records")
        
        print(f"\n✓ Saved {len(inverter_files)} hourly inverter files ({total_records:,} total records)")
        return True
    
    def aggregate_inverters_to_daily(self):
        """Aggregate inverter files to daily resolution - saves per inverter."""
        print("\n" + "─"*40)
        print("AGGREGATING INVERTERS TO DAILY")
        print("─"*40)
        
        input_dir = Path(self.config['output_dir']) / self.config['15min_dirname']
        output_dir = Path(self.config['output_dir']) / self.config['daily_dirname']
        output_dir.mkdir(parents=True, exist_ok=True)
        
        inverter_files = sorted(input_dir.glob('inverter_*.csv'))
        if not inverter_files:
            return None
        
        total_records = 0
        
        for inv_file in inverter_files:
            print(f"  Processing {inv_file.name}...")
            df = pd.read_csv(inv_file, parse_dates=['timestamp'])
            df['date'] = df['timestamp'].dt.date
            
            agg_dict = self._get_aggregation_rules(df)
            if agg_dict:
                daily = df.groupby('date').agg(agg_dict).reset_index()
                daily.columns = ['_'.join(col).strip('_') if isinstance(col, tuple) else col 
                                for col in daily.columns.values]
                
                # Save individual inverter file
                output_file = output_dir / inv_file.name
                daily.to_csv(output_file, index=False)
                total_records += len(daily)
                print(f"    → {output_file.name}: {len(daily):,} records")
        
        print(f"\n✓ Saved {len(inverter_files)} daily inverter files ({total_records:,} total records)")
        return True
    
    def _get_aggregation_rules(self, df):
        """Get aggregation rules - energy is now incremental so we sum it."""
        agg_dict = {}
        
        # Energy - sum (now incremental, not cumulative)
        energy_cols = [col for col in df.columns if 'energy' in col.lower() or 'yield' in col.lower()]
        for col in energy_cols:
            agg_dict[col] = 'sum'
        
        # Power - mean
        power_cols = [col for col in df.columns if 'power' in col.lower() and col not in energy_cols]
        for col in power_cols:
            agg_dict[col] = 'mean'
        
        # Electrical - mean
        electrical_cols = [col for col in df.columns if any(x in col.lower() for x in ['current', 'voltage', 'frequency'])]
        for col in electrical_cols:
            if col not in agg_dict:
                agg_dict[col] = 'mean'
        
        # Performance - mean
        perf_cols = [col for col in df.columns if any(x in col.lower() for x in ['efficiency', 'performance', 'factor', 'ratio'])]
        for col in perf_cols:
            if col not in agg_dict:
                agg_dict[col] = 'mean'
        
        return agg_dict
    
    # ============================================================================
    # SENSOR/SITE/SOILING PROCESSING
    # ============================================================================
    
    def load_and_save_sensor_data(self):
        """Load and save sensor data at 15-min resolution."""
        print("\n" + "─"*40)
        print("PROCESSING SENSOR DATA")
        print("─"*40)
        
        source_path = Path(self.config['source_dir'])
        pattern = self.config['sensor_pattern']
        files = list(source_path.rglob(pattern))
        
        if not files:
            print("  No sensor files found")
            return False
        
        output_15min = Path(self.config['output_dir']) / self.config['15min_dirname']
        output_15min.mkdir(parents=True, exist_ok=True)
        output_file = output_15min / 'sensors.csv'
        
        all_data = []
        
        for file_path in sorted(files):
            print(f"  Processing: {file_path.name}")
            df = self.parse_csv_with_semicolon(file_path)
            if df is None:
                continue
            
            timestamp_col = [col for col in df.columns if 'date' in col.lower() and 'time' in col.lower()]
            if not timestamp_col:
                continue
            
            timestamp_col = timestamp_col[0]
            df['timestamp'] = pd.to_datetime(df[timestamp_col], errors='coerce')
            df = df.dropna(subset=['timestamp'])
            
            # Rename columns
            renamed_cols = {}
            for col in df.columns:
                if col != timestamp_col:
                    metric_name = self.parse_column_name(col)
                    if metric_name != col.lower():
                        renamed_cols[col] = metric_name
            
            df = df.rename(columns=renamed_cols)
            
            # Convert to numeric - only for columns that exist
            for col in df.columns:
                if col != 'timestamp':
                    try:
                        df[col] = pd.to_numeric(df[col], errors='coerce')
                    except:
                        pass  # Skip if conversion fails
            
            all_data.append(df)
        
        if all_data:
            combined = pd.concat(all_data, ignore_index=True)
            combined = combined.drop_duplicates(subset=['timestamp']).sort_values('timestamp')
            combined.to_csv(output_file, index=False)
            print(f"✓ Saved: {output_file.name} ({len(combined):,} records)")
            return True
        
        return False
    
    def aggregate_sensors_to_hourly(self):
        """Aggregate sensor data to hourly."""
        input_file = Path(self.config['output_dir']) / self.config['15min_dirname'] / 'sensors.csv'
        if not input_file.exists():
            return None
        
        df = pd.read_csv(input_file, parse_dates=['timestamp'])
        df['hour'] = df['timestamp'].dt.floor('H')
        
        # Mean for all sensor data
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        agg_dict = {col: 'mean' for col in numeric_cols}
        
        hourly = df.groupby('hour').agg(agg_dict).reset_index()
        hourly = hourly.rename(columns={'hour': 'timestamp'})
        
        output_dir = Path(self.config['output_dir']) / self.config['hourly_dirname']
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / 'sensors.csv'
        hourly.to_csv(output_file, index=False)
        print(f"✓ Saved: {output_file} ({len(hourly):,} records)")
        return hourly
    
    def aggregate_sensors_to_daily(self):
        """Aggregate sensor data to daily."""
        input_file = Path(self.config['output_dir']) / self.config['15min_dirname'] / 'sensors.csv'
        if not input_file.exists():
            return None
        
        df = pd.read_csv(input_file, parse_dates=['timestamp'])
        df['date'] = df['timestamp'].dt.date
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        agg_dict = {col: 'mean' for col in numeric_cols}
        
        daily = df.groupby('date').agg(agg_dict).reset_index()
        
        output_dir = Path(self.config['output_dir']) / self.config['daily_dirname']
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / 'sensors.csv'
        daily.to_csv(output_file, index=False)
        print(f"✓ Saved: {output_file} ({len(daily):,} records)")
        return daily
    
    def aggregate_site_to_hourly(self):
        """Aggregate site data to hourly."""
        input_file = Path(self.config['output_dir']) / self.config['15min_dirname'] / 'site.csv'
        if not input_file.exists():
            print("  No site data to aggregate")
            return None
        
        df = pd.read_csv(input_file, parse_dates=['timestamp'])
        df['hour'] = df['timestamp'].dt.floor('H')
        
        # Mean for site data
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        agg_dict = {col: 'mean' for col in numeric_cols}
        
        hourly = df.groupby('hour').agg(agg_dict).reset_index()
        hourly = hourly.rename(columns={'hour': 'timestamp'})
        
        output_dir = Path(self.config['output_dir']) / self.config['hourly_dirname']
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / 'site.csv'
        hourly.to_csv(output_file, index=False)
        print(f"✓ Saved: {output_file} ({len(hourly):,} records)")
        return hourly
    
    def aggregate_site_to_daily(self):
        """Aggregate site data to daily."""
        input_file = Path(self.config['output_dir']) / self.config['15min_dirname'] / 'site.csv'
        if not input_file.exists():
            print("  No site data to aggregate")
            return None
        
        df = pd.read_csv(input_file, parse_dates=['timestamp'])
        df['date'] = df['timestamp'].dt.date
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        agg_dict = {col: 'mean' for col in numeric_cols}
        
        daily = df.groupby('date').agg(agg_dict).reset_index()
        
        output_dir = Path(self.config['output_dir']) / self.config['daily_dirname']
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / 'site.csv'
        daily.to_csv(output_file, index=False)
        print(f"✓ Saved: {output_file} ({len(daily):,} records)")
        return daily
    
    def aggregate_soiling_to_hourly(self):
        """Aggregate soiling data to hourly."""
        input_file = Path(self.config['output_dir']) / self.config['15min_dirname'] / 'soiling.csv'
        if not input_file.exists():
            print("  No soiling data to aggregate")
            return None
        
        df = pd.read_csv(input_file, parse_dates=['timestamp'])
        df['hour'] = df['timestamp'].dt.floor('H')
        
        # Mean for soiling data
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        agg_dict = {col: 'mean' for col in numeric_cols}
        
        hourly = df.groupby('hour').agg(agg_dict).reset_index()
        hourly = hourly.rename(columns={'hour': 'timestamp'})
        
        output_dir = Path(self.config['output_dir']) / self.config['hourly_dirname']
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / 'soiling.csv'
        hourly.to_csv(output_file, index=False)
        print(f"✓ Saved: {output_file} ({len(hourly):,} records)")
        return hourly
    
    def aggregate_soiling_to_daily(self):
        """Aggregate soiling data to daily."""
        input_file = Path(self.config['output_dir']) / self.config['15min_dirname'] / 'soiling.csv'
        if not input_file.exists():
            print("  No soiling data to aggregate")
            return None
        
        df = pd.read_csv(input_file, parse_dates=['timestamp'])
        df['date'] = df['timestamp'].dt.date
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        agg_dict = {col: 'mean' for col in numeric_cols}
        
        daily = df.groupby('date').agg(agg_dict).reset_index()
        
        output_dir = Path(self.config['output_dir']) / self.config['daily_dirname']
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / 'soiling.csv'
        daily.to_csv(output_file, index=False)
        print(f"✓ Saved: {output_file} ({len(daily):,} records)")
        return daily
    
    # Similar functions for site and soiling...
    def load_and_save_site_data(self):
        """Load and save site data at 15-min resolution."""
        print("\n" + "─"*40)
        print("PROCESSING SITE DATA")
        print("─"*40)
        
        source_path = Path(self.config['source_dir'])
        pattern = self.config['site_pattern']
        files = list(source_path.rglob(pattern))
        
        if not files:
            print("  No site files found")
            return False
        
        output_15min = Path(self.config['output_dir']) / self.config['15min_dirname']
        output_file = output_15min / 'site.csv'
        
        all_data = []
        
        for file_path in sorted(files):
            print(f"  Processing: {file_path.name}")
            df = self.parse_csv_with_semicolon(file_path)
            if df is None:
                continue
            
            timestamp_col = [col for col in df.columns if 'date' in col.lower() and 'time' in col.lower()]
            if not timestamp_col:
                continue
            
            timestamp_col = timestamp_col[0]
            df['timestamp'] = pd.to_datetime(df[timestamp_col], errors='coerce')
            df = df.dropna(subset=['timestamp'])
            
            renamed_cols = {}
            for col in df.columns:
                if col != timestamp_col:
                    metric_name = self.parse_column_name(col)
                    if metric_name != col.lower():
                        renamed_cols[col] = metric_name
            
            df = df.rename(columns=renamed_cols)
            
            for col in df.columns:
                if col != 'timestamp':
                    try:
                        df[col] = pd.to_numeric(df[col], errors='coerce')
                    except:
                        pass
            
            all_data.append(df)
        
        if all_data:
            combined = pd.concat(all_data, ignore_index=True)
            combined = combined.drop_duplicates(subset=['timestamp']).sort_values('timestamp')
            combined.to_csv(output_file, index=False)
            print(f"✓ Saved: {output_file.name} ({len(combined):,} records)")
            return True
        
        return False
    
    def load_and_save_soiling_data(self):
        """Load and save soiling data."""
        print("\n" + "─"*40)
        print("PROCESSING SOILING DATA")
        print("─"*40)
        
        source_path = Path(self.config['source_dir'])
        pattern = self.config.get('soiling_pattern', '*oiling*.csv')
        files = list(source_path.rglob(pattern))
        
        if not files:
            print("  No soiling files found")
            return False
        
        output_15min = Path(self.config['output_dir']) / self.config['15min_dirname']
        output_file = output_15min / 'soiling.csv'
        
        all_data = []
        
        for file_path in sorted(files):
            print(f"  Processing: {file_path.name}")
            df = self.parse_csv_with_semicolon(file_path)
            if df is None:
                continue
            
            timestamp_col = [col for col in df.columns if 'date' in col.lower() and 'time' in col.lower()]
            if not timestamp_col:
                continue
            
            timestamp_col = timestamp_col[0]
            df['timestamp'] = pd.to_datetime(df[timestamp_col], errors='coerce')
            df = df.dropna(subset=['timestamp'])
            
            renamed_cols = {}
            for col in df.columns:
                if col != timestamp_col:
                    metric_name = self.parse_column_name(col)
                    if metric_name != col.lower():
                        renamed_cols[col] = metric_name
            
            df = df.rename(columns=renamed_cols)
            
            for col in df.columns:
                if col != 'timestamp':
                    try:
                        df[col] = pd.to_numeric(df[col], errors='coerce')
                    except:
                        pass
            
            all_data.append(df)
        
        if all_data:
            combined = pd.concat(all_data, ignore_index=True)
            combined = combined.drop_duplicates(subset=['timestamp']).sort_values('timestamp')
            combined.to_csv(output_file, index=False)
            print(f"✓ Saved: {output_file.name} ({len(combined):,} records)")
            return True
        
        return False
    
    # ============================================================================
    # STRING DATA PROCESSING
    # ============================================================================
    
    def load_and_save_string_data(self):
        """Load and save string-level DC data."""
        print("\n" + "─"*40)
        print("PROCESSING STRING DATA")
        print("─"*40)
        
        source_path = Path(self.config['source_dir'])
        
        # Process each string data type
        string_types = {
            'dc_current': self.config.get('string_current_pattern', 'String*Current*.csv'),
            'dc_energy': self.config.get('string_energy_pattern', 'String*Energy*.csv'),
            'dc_power': self.config.get('string_power_pattern', 'String*Power*.csv'),
        }
        
        output_15min = Path(self.config['output_dir']) / self.config['15min_dirname']
        output_15min.mkdir(parents=True, exist_ok=True)
        
        files_processed = False
        
        for data_type, pattern in string_types.items():
            files = list(source_path.rglob(pattern))
            
            if not files:
                print(f"  No {data_type} files found")
                continue
            
            print(f"\n  Processing {data_type}...")
            all_data = []
            
            for file_path in sorted(files):
                print(f"    {file_path.name}")
                df = self.parse_csv_with_semicolon(file_path)
                if df is None:
                    continue
                
                timestamp_col = [col for col in df.columns if 'date' in col.lower() and 'time' in col.lower()]
                if not timestamp_col:
                    continue
                
                timestamp_col = timestamp_col[0]
                df['timestamp'] = pd.to_datetime(df[timestamp_col], errors='coerce')
                df = df.dropna(subset=['timestamp'])
                
                # Rename columns - simplify string names
                renamed_cols = {}
                for col in df.columns:
                    if col != timestamp_col and 'string:' in col.lower():
                        # Extract inverter and string info from "String: 1.01.05-3 DC_Current 06 (Avg)"
                        # Keep it as is but convert to lowercase with underscores
                        simple_name = col.lower().replace('string:', 'str').replace(' ', '_').replace('(', '').replace(')', '').replace(':', '_')
                        renamed_cols[col] = simple_name
                
                df = df.rename(columns=renamed_cols)
                
                # Convert to numeric
                for col in df.columns:
                    if col != 'timestamp':
                        try:
                            df[col] = pd.to_numeric(df[col], errors='coerce')
                        except:
                            pass
                
                all_data.append(df)
            
            if all_data:
                combined = pd.concat(all_data, ignore_index=True)
                combined = combined.drop_duplicates(subset=['timestamp']).sort_values('timestamp')
                
                output_file = output_15min / f'strings_{data_type}.csv'
                combined.to_csv(output_file, index=False)
                print(f"  ✓ Saved: {output_file.name} ({len(combined):,} records, {len(combined.columns)-1} string channels)")
                files_processed = True
        
        return files_processed
    
    def aggregate_strings_to_hourly(self):
        """Aggregate string data to hourly resolution."""
        print("\n" + "─"*40)
        print("AGGREGATING STRINGS TO HOURLY")
        print("─"*40)
        
        input_dir = Path(self.config['output_dir']) / self.config['15min_dirname']
        output_dir = Path(self.config['output_dir']) / self.config['hourly_dirname']
        output_dir.mkdir(parents=True, exist_ok=True)
        
        string_files = sorted(input_dir.glob('strings_*.csv'))
        if not string_files:
            print("  No string files to aggregate")
            return False
        
        for string_file in string_files:
            print(f"  Processing {string_file.name}...")
            df = pd.read_csv(string_file, parse_dates=['timestamp'])
            df['hour'] = df['timestamp'].dt.floor('H')
            
            # Mean for all string data (both current and energy)
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            agg_dict = {col: 'mean' for col in numeric_cols}
            
            hourly = df.groupby('hour').agg(agg_dict).reset_index()
            hourly = hourly.rename(columns={'hour': 'timestamp'})
            
            output_file = output_dir / string_file.name
            hourly.to_csv(output_file, index=False)
            print(f"    → {output_file.name}: {len(hourly):,} records")
        
        print(f"  ✓ Saved {len(string_files)} hourly string files")
        return True
    
    def aggregate_strings_to_daily(self):
        """Aggregate string data to daily resolution."""
        print("\n" + "─"*40)
        print("AGGREGATING STRINGS TO DAILY")
        print("─"*40)
        
        input_dir = Path(self.config['output_dir']) / self.config['15min_dirname']
        output_dir = Path(self.config['output_dir']) / self.config['daily_dirname']
        output_dir.mkdir(parents=True, exist_ok=True)
        
        string_files = sorted(input_dir.glob('strings_*.csv'))
        if not string_files:
            print("  No string files to aggregate")
            return False
        
        for string_file in string_files:
            print(f"  Processing {string_file.name}...")
            df = pd.read_csv(string_file, parse_dates=['timestamp'])
            df['date'] = df['timestamp'].dt.date
            
            # Mean for all string data
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            agg_dict = {col: 'mean' for col in numeric_cols}
            
            daily = df.groupby('date').agg(agg_dict).reset_index()
            
            output_file = output_dir / string_file.name
            daily.to_csv(output_file, index=False)
            print(f"    → {output_file.name}: {len(daily):,} records")
        
        print(f"  ✓ Saved {len(string_files)} daily string files")
        return True


def process_pv_data(config):
    """Main processing function with cumulative energy fix."""
    
    print("\n" + "="*80)
    print("PV DATA PROCESSING - WITH CUMULATIVE ENERGY FIX")
    print("="*80)
    print("\nNOTE: energy_ac is cumulative Wh → converting to incremental")
    print("="*80)
    
    try:
        processor = PVDataProcessor(config)
        
        # 1. Load and save at 15-min resolution
        print("\n" + "="*80)
        print("PHASE 1: SAVE 15-MIN RESOLUTION DATA")
        print("="*80)
        
        processor.load_and_save_inverter_files()
        processor.load_and_save_sensor_data()
        processor.load_and_save_site_data()
        processor.load_and_save_soiling_data()
        processor.load_and_save_string_data()
        
        # 2. Aggregate to hourly
        print("\n" + "="*80)
        print("PHASE 2: AGGREGATE TO HOURLY")
        print("="*80)
        
        processor.aggregate_inverters_to_hourly()
        processor.aggregate_sensors_to_hourly()
        processor.aggregate_site_to_hourly()
        processor.aggregate_soiling_to_hourly()
        processor.aggregate_strings_to_hourly()
        
        # 3. Aggregate to daily
        print("\n" + "="*80)
        print("PHASE 3: AGGREGATE TO DAILY")
        print("="*80)
        
        processor.aggregate_inverters_to_daily()
        processor.aggregate_sensors_to_daily()
        processor.aggregate_site_to_daily()
        processor.aggregate_soiling_to_daily()
        processor.aggregate_strings_to_daily()
        
        print("\n" + "="*80)
        print("✓ PROCESSING COMPLETE")
        print("="*80)
        print("\nGenerated files with corrected energy calculations:")
        print("  15min_resolution/")
        print("    - inverter_01.csv, ... (with incremental energy_ac)")
        print("    - sensors.csv, site.csv, soiling.csv")
        print("    - strings_dc_*.csv")
        print("\n  hourly_resolution/")
        print("    - inverter_01.csv, ... (summed incremental energy)")
        print("    - sensors.csv, site.csv, soiling.csv")
        print("    - strings_dc_*.csv")
        print("\n  daily_resolution/")
        print("    - inverter_01.csv, ... (summed incremental energy)")
        print("    - sensors.csv, site.csv, soiling.csv")
        print("    - strings_dc_*.csv")
        print("="*80)
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False