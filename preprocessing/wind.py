import pandas as pd
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')


class WindDataProcessor:
    """Process wind farm SCADA and alarm data with proper cumulative power handling."""
    
    def __init__(self, config):
        """
        Initialize the processor.
        
        Parameters:
        -----------
        config : dict
            Wind preprocessing configuration
        """
        self.config = config
        self.scada_data = None
        self.alarm_data = None
        self.consolidated_data = None
        
    def load_scada_files(self):
        """Load all SCADA data files."""
        source_path = Path(self.config['source_dir'])
        pattern = self.config['scada_pattern']
        files = list(source_path.glob(pattern))
        
        if not files:
            print(f"  No SCADA files found matching pattern: {pattern}")
            return None
        
        print(f"\n- Found {len(files)} SCADA file(s)")
        
        all_data = []
        
        for file_path in sorted(files):
            print(f"   Processing: {file_path.name}")
            
            try:
                xls = pd.ExcelFile(file_path)
                
                for sheet_name in xls.sheet_names:
                    print(f"     - Sheet: {sheet_name}")
                    
                    df = pd.read_excel(file_path, sheet_name=sheet_name)
                    df['source_file'] = file_path.name
                    df['source_sheet'] = sheet_name
                    
                    all_data.append(df)
                    
            except Exception as e:
                print(f"     - Error reading {file_path.name}: {e}")
                continue
        
        if not all_data:
            print("- No SCADA data loaded")
            return None
        
        combined_df = pd.concat(all_data, ignore_index=True)
        print(f"\n- Loaded {len(combined_df):,} SCADA records")
        
        return combined_df
    
    def reshape_scada_to_long_format(self, df):
        """Reshape SCADA data from wide to long format."""
        print("\n- Reshaping SCADA data to long format...")
        
        df['timestamp'] = pd.to_datetime(df['PCTimeStamp'], errors='coerce')
        df = df.dropna(subset=['timestamp'])
        
        turbine_prefixes = self.config['turbine_prefixes']
        column_patterns = self.config['scada_column_patterns']
        
        turbine_dfs = []
        
        for turbine_id in turbine_prefixes:
            print(f"   Processing turbine: {turbine_id}")
            
            turbine_df = pd.DataFrame()
            turbine_df['timestamp'] = df['timestamp']
            turbine_df['turbine_id'] = turbine_id
            
            for standard_name, pattern in column_patterns.items():
                col_name = turbine_id + pattern
                matching_cols = [c for c in df.columns if col_name.lower().replace(' ', '') in c.lower().replace(' ', '')]
                
                if matching_cols:
                    actual_col = matching_cols[0]
                    turbine_df[standard_name] = df[actual_col]
            
            if 'source_file' in df.columns:
                turbine_df['source_file'] = df['source_file']
            if 'source_sheet' in df.columns:
                turbine_df['source_sheet'] = df['source_sheet']
            
            turbine_dfs.append(turbine_df)
        
        long_df = pd.concat(turbine_dfs, ignore_index=True)
        print(f"- Reshaped to {len(long_df):,} records ({len(turbine_prefixes)} turbines)")
        
        return long_df
    
    def calculate_hourly_energy(self, df):
        """
        Calculate hourly energy from cumulative power values.
        
        CRITICAL: active_power and reactive_power are cumulative Wh values.
        This converts them to hourly kWh by taking differences.
        
        Special handling:
        1. ALL metrics = 0 → Missing/offline data (drop entirely)
        2. Time gaps > 2 hours → Treat next row as first measurement (drop)
        3. Power = 0 but other sensors active → Turbine stopped (keep as 0)
        4. Previous row = 0 → treat current as first measurement (drop)
        5. Negative diffs → counter reset (drop)
        """
        print("\n- Converting cumulative power (Wh) to hourly energy (kWh)...")
        
        df = df.sort_values(['turbine_id', 'timestamp'])
        initial_rows = len(df)
        
        # Detect completely offline rows (all sensor values are 0)
        # These are missing data, not turbine stopped
        sensor_cols = [col for col in df.columns if col not in [
            'turbine_id', 'timestamp', 'date', 'hour', 'month', 'year', 
            'source_file', 'year_month'
        ]]
        
        if sensor_cols:
            # Check if ALL numeric columns are zero
            numeric_cols = df[sensor_cols].select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                df['all_zeros'] = (df[numeric_cols] == 0).all(axis=1)
                offline_count = df['all_zeros'].sum()
                
                if offline_count > 0:
                    print(f"   - Detected {offline_count:,} completely offline rows (all sensors = 0)")
                    print(f"   - Treating these as missing data (will drop)")
                    df = df[~df['all_zeros']].copy()
                    df = df.drop('all_zeros', axis=1)
        
        # Detect time gaps (missing dates/hours)
        # Calculate time difference from previous row for each turbine
        df['prev_timestamp'] = df.groupby('turbine_id')['timestamp'].shift(1)
        df['time_gap_hours'] = (df['timestamp'] - df['prev_timestamp']).dt.total_seconds() / 3600
        
        # Flag rows after large time gaps (> 2 hours means missing data)
        # These should be treated as "first measurements" and dropped
        df['after_gap'] = df['time_gap_hours'] > 2
        gap_count = df['after_gap'].sum()
        
        if gap_count > 0:
            print(f"   - Detected {gap_count:,} rows after time gaps (> 2 hours)")
            print(f"   - These will be treated as first measurements (dropped)")
        
        if 'active_power' in df.columns:
            print("   - Processing active power: cumulative Wh → hourly kWh")
            
            # Calculate raw diff
            df['energy_kwh_raw'] = df.groupby('turbine_id')['active_power'].diff()
            
            # Get previous row's active_power
            df['prev_active_power'] = df.groupby('turbine_id')['active_power'].shift(1)
            
            # Set energy based on conditions:
            # - If after time gap → NaN (can't calculate diff across missing dates, but keep row for other sensors)
            # - If current = 0 → energy = 0 (turbine stopped, but sensors working)
            # - If previous = 0 or NaN → energy = NaN (first measurement or after stop)
            # - If diff < 0 → energy = NaN (counter reset)
            # - Otherwise → use diff
            # 
            # CRITICAL: Why we keep rows after gaps:
            # 1. The cumulative active_power value is still valid (includes energy from gap period)
            # 2. We can't calculate hourly energy for that row (gap period energy is unknown)
            # 3. But the NEXT row can still calculate correctly using .diff() with this row's cumulative value
            # 4. Example: Hour 10: 1000 Wh, Gap, Hour 13: 1500 Wh (NaN energy), Hour 14: 1600 Wh
            #    - Hour 13: energy_kwh = NaN (can't calculate across gap)
            #    - Hour 14: energy_kwh = 1600 - 1500 = 100 Wh (correct, uses Hour 13's cumulative)
            # 5. Daily aggregation: NaN energy is ignored in sums (correct - we don't know gap energy)
            #    but sensor data (wind speed, temp) from gap rows contributes to means (also correct)
            df['energy_kwh'] = np.where(
                df['after_gap'],
                np.nan,  # After time gap - can't calculate hourly energy across gap, but keep sensor data
                np.where(
                    df['active_power'] == 0,
                    0.0,  # Turbine stopped (sensors still working)
                    np.where(
                        (df['prev_active_power'].isna()) | (df['prev_active_power'] == 0),
                        np.nan,  # First measurement or after zero
                        np.where(
                            df['energy_kwh_raw'] < 0,
                            np.nan,  # Counter reset
                            df['energy_kwh_raw']  # Valid measurement
                        )
                    )
                )
            )
            
            df['power_kw'] = df['energy_kwh']  # For hourly readings
            
            # Clean up temporary columns (keep 'after_gap' for now - need it to decide which rows to keep)
            df = df.drop(['energy_kwh_raw', 'prev_active_power', 'prev_timestamp', 'time_gap_hours'], axis=1)
        
        if 'reactive_power' in df.columns:
            print("   - Processing reactive power: cumulative VArh → hourly kVArh")
            
            # Same logic for reactive power (time gap already calculated above)
            df['prev_timestamp'] = df.groupby('turbine_id')['timestamp'].shift(1)
            df['time_gap_hours'] = (df['timestamp'] - df['prev_timestamp']).dt.total_seconds() / 3600
            df['after_gap'] = df['time_gap_hours'] > 2
            
            df['reactive_energy_kvarh_raw'] = df.groupby('turbine_id')['reactive_power'].diff()
            df['prev_reactive_power'] = df.groupby('turbine_id')['reactive_power'].shift(1)
            
            df['reactive_energy_kvarh'] = np.where(
                df['after_gap'],
                np.nan,
                np.where(
                    df['reactive_power'] == 0,
                    0.0,
                    np.where(
                        (df['prev_reactive_power'].isna()) | (df['prev_reactive_power'] == 0),
                        np.nan,
                        np.where(
                            df['reactive_energy_kvarh_raw'] < 0,
                            np.nan,
                            df['reactive_energy_kvarh_raw']
                        )
                    )
                )
            )
            
            df['reactive_power_kvar'] = df['reactive_energy_kvarh']
            
            # Clean up temporary columns (keep 'after_gap' for now - need it to decide which rows to keep)
            df = df.drop(['reactive_energy_kvarh_raw', 'prev_reactive_power', 'prev_timestamp', 'time_gap_hours'], axis=1)
        
        # Count and report what we're dropping
        if 'energy_kwh' in df.columns:
            # Before dropping, identify rows after gaps (these have valid sensor data we want to keep)
            gap_rows_with_data = 0
            if 'after_gap' in df.columns:
                gap_rows_with_data = df['after_gap'].sum()
            
            null_count = df['energy_kwh'].isna().sum()
            zero_count = (df['energy_kwh'] == 0).sum()
            valid_count = ((df['energy_kwh'] > 0) & df['energy_kwh'].notna()).sum()
            
            print(f"   - Energy breakdown:")
            print(f"     - Valid measurements: {valid_count:,}")
            print(f"     - Zero values (stopped): {zero_count:,}")
            print(f"     - Missing energy (first/reset/gap): {null_count:,}")
            if gap_rows_with_data > 0:
                print(f"       - Note: {gap_rows_with_data:,} rows after gaps will be kept (valid sensor data, energy=NaN)")
            
            # IMPORTANT: Keep rows after gaps even though energy is NaN
            # They have valid sensor data (wind speed, temperature, etc.) that should be included in aggregations
            # Only drop rows where energy is NaN AND it's NOT after a gap (first measurements, counter resets)
            # Rows after gaps: keep them (they have valid sensor data, just can't calculate energy across gap)
            # Other NaN rows: drop them (truly invalid - first measurement or counter reset)
            
            # Create a flag for rows we want to keep (after gaps) vs drop (other NaN)
            if 'after_gap' in df.columns:
                # Keep rows after gaps (they have valid sensor data)
                # Drop only rows where energy is NaN AND it's NOT after a gap
                rows_to_drop = df['energy_kwh'].isna() & ~df['after_gap']
                drop_count = rows_to_drop.sum()
                if drop_count > 0:
                    print(f"     - Dropping {drop_count:,} rows with invalid energy (first/reset, not gaps)")
                df = df[~rows_to_drop].copy()
            else:
                # Fallback: if after_gap column was removed, drop all NaN energy rows
                df = df.dropna(subset=['energy_kwh'])
        
        if 'reactive_energy_kvarh' in df.columns:
            # Apply same logic: keep rows after gaps (they have valid sensor data)
            # Only drop rows where reactive energy is NaN AND it's NOT after a gap
            if 'after_gap' in df.columns:
                rows_to_drop_reactive = df['reactive_energy_kvarh'].isna() & ~df['after_gap']
                if rows_to_drop_reactive.sum() > 0:
                    df = df[~rows_to_drop_reactive].copy()
            else:
                # Fallback: drop all NaN reactive energy rows
                df = df.dropna(subset=['reactive_energy_kvarh'])
        
        # Now drop the 'after_gap' column if it still exists (after handling both active and reactive)
        if 'after_gap' in df.columns:
            df = df.drop('after_gap', axis=1)
        
        final_rows = len(df)
        retained_pct = (final_rows / initial_rows * 100) if initial_rows > 0 else 0
        dropped_total = initial_rows - final_rows
        
        print(f"   - Result: {final_rows:,} records ({retained_pct:.1f}% retained)")
        print(f"   - Total dropped: {dropped_total:,} records")
        
        return df
    
    def clean_scada_data(self, df):
        """Clean and validate SCADA data."""
        print("\n- Cleaning SCADA data...")
        
        initial_rows = len(df)
        
        df = df.dropna(subset=['timestamp'])
        df = df.drop_duplicates(subset=['timestamp', 'turbine_id'], keep='first')
        
        removed = initial_rows - len(df)
        print(f"   - Removed {removed:,} invalid/duplicate records ({removed/initial_rows*100:.1f}%)")
        
        # CRITICAL: Calculate hourly energy
        df = self.calculate_hourly_energy(df)
        
        # Add time features
        df['date'] = df['timestamp'].dt.date
        df['hour'] = df['timestamp'].dt.hour
        df['month'] = df['timestamp'].dt.month
        df['year'] = df['timestamp'].dt.year
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        
        return df
    
    def aggregate_to_daily(self, df):
        """Aggregate to daily level using hourly energy."""
        print("\n- Aggregating to daily level...")
        
        if 'date' not in df.columns:
            df['date'] = df['timestamp'].dt.date if 'timestamp' in df.columns else None
        
        agg_dict = {}
        
        # Sum hourly energy to get daily total
        if 'energy_kwh' in df.columns:
            agg_dict['energy_kwh'] = 'sum'
            print("   - Summing hourly energy → daily total")
        
        if 'power_kw' in df.columns:
            agg_dict['power_kw'] = ['mean', 'max', 'min', 'std']
        
        # Keep last cumulative value
        if 'active_power' in df.columns:
            agg_dict['active_power'] = 'last'
            print("   - Keeping last cumulative value")
        
        if 'reactive_energy_kvarh' in df.columns:
            agg_dict['reactive_energy_kvarh'] = 'sum'
        
        if 'reactive_power_kvar' in df.columns:
            agg_dict['reactive_power_kvar'] = ['mean', 'max']
        
        # Wind & environment
        for col, agg in [('wind_speed', ['mean', 'max', 'min', 'std']),
                        ('wind_direction', ['mean']),
                        ('temperature', ['mean', 'min', 'max']),
                        ('grid_frequency', ['mean', 'std']),
                        ('grid_cosphi', ['mean'])]:
            if col in df.columns:
                agg_dict[col] = agg
        
        # Mechanical & temps
        optional = {
            'generator_rpm': ['mean'], 'rotor_rpm': ['mean'],
            'pitch_angle': ['mean', 'std'], 'nacelle_direction': ['mean'],
            'possible_power': ['mean', 'max'], 'power_reference': ['mean'],
            'generator_phase1_temp': ['mean', 'max'],
            'generator_phase2_temp': ['mean', 'max'],
            'generator_phase3_temp': ['mean', 'max'],
            'generator_bearing_temp': ['mean', 'max'],
            'generator_bearing2_temp': ['mean', 'max'],
            'gear_bearing_temp': ['mean', 'max'],
            'gear_oil_temp': ['mean', 'max'],
        }
        
        for col, aggs in optional.items():
            if col in df.columns:
                agg_dict[col] = aggs
        
        daily = df.groupby(['date', 'turbine_id']).agg(agg_dict).reset_index()
        daily.columns = ['_'.join(col).strip('_') if isinstance(col, tuple) else col 
                        for col in daily.columns.values]
        
        # Rename for clarity
        if 'energy_kwh_sum' in daily.columns:
            daily = daily.rename(columns={'energy_kwh_sum': 'daily_energy_kwh'})
        
        # Calculate metrics
        if 'power_kw_mean' in daily.columns:
            RATED_CAPACITY_KW = 3000
            daily['capacity_factor_pct'] = (daily['power_kw_mean'] / RATED_CAPACITY_KW) * 100
            print(f"   - Calculated capacity factor (rated: {RATED_CAPACITY_KW} kW)")
        
        if 'power_kw' in df.columns:
            availability = df.groupby(['date', 'turbine_id'])['power_kw'].apply(
                lambda x: (x > 0).mean() * 100
            ).reset_index()
            availability.columns = ['date', 'turbine_id', 'availability_pct']
            daily = daily.merge(availability, on=['date', 'turbine_id'], how='left')
            print(f"   - Calculated availability")
        
        print(f"   - Created {len(daily):,} daily records")
        return daily
    
    def load_alarm_data(self):
        """Load alarm data."""
        source_path = Path(self.config['source_dir'])
        pattern = self.config['alarm_pattern']
        files = list(source_path.glob(pattern))
        
        if not files:
            print(f"\n  - No alarm files found")
            return None
        
        print(f"\n- Found {len(files)} alarm file(s)")
        all_alarms = []
        
        for file_path in files:
            print(f"   Processing: {file_path.name}")
            try:
                xls = pd.ExcelFile(file_path)
                for sheet_name in xls.sheet_names:
                    df = pd.read_excel(file_path, sheet_name=sheet_name)
                    df['source_year'] = sheet_name
                    all_alarms.append(df)
            except Exception as e:
                print(f"     - Error: {e}")
        
        if not all_alarms:
            return None
        
        combined = pd.concat(all_alarms, ignore_index=True)
        print(f"\n- Loaded {len(combined):,} alarm records")
        return combined
    
    def find_column(self, df, possible_names):
        """Find column from possible names."""
        df_cols_lower = [col.lower() for col in df.columns]
        for name in possible_names:
            if name.lower() in df_cols_lower:
                return df.columns[df_cols_lower.index(name.lower())]
        return None
    
    def process_alarm_data(self, df):
        """Process alarm data with Greek AM/PM format handling."""
        print("\n- Processing alarm data...")
        
        alarm_cols = self.config['alarm_columns']
        column_map = {}
        
        for standard_name, possible_names in alarm_cols.items():
            found = self.find_column(df, possible_names)
            if found:
                column_map[found] = standard_name
        
        df = df.rename(columns=column_map)
        
        def parse_greek_datetime(dt_str):
            """Parse datetime with Greek AM/PM indicators."""
            if pd.isna(dt_str):
                return pd.NaT
            
            # Convert to string if not already
            dt_str = str(dt_str)
            
            # Replace Greek AM/PM indicators with standard ones
            # ìì or πμ = AM (morning)
            # ðì or μμ = PM (afternoon/evening)
            replacements = {
                'ìì': 'AM',
                'πμ': 'AM',
                'ðì': 'PM',
                'μμ': 'PM',
                'ÌÌ': 'AM',  # Uppercase variants
                'ΠΜ': 'AM',
                'ÐÌ': 'PM',
                'ΜΜ': 'PM'
            }
            
            for greek, english in replacements.items():
                dt_str = dt_str.replace(greek, english)
            
            # Try to parse
            try:
                return pd.to_datetime(dt_str, errors='coerce')
            except:
                return pd.NaT
        
        if 'timestamp_start' in df.columns:
            print("   - Parsing start timestamps (handling Greek AM/PM)...")
            df['timestamp_start'] = df['timestamp_start'].apply(parse_greek_datetime)
            parsed_count = df['timestamp_start'].notna().sum()
            print(f"     - Successfully parsed: {parsed_count}/{len(df)} timestamps")
        
        if 'timestamp_end' in df.columns:
            print("   - Parsing end timestamps (handling Greek AM/PM)...")
            df['timestamp_end'] = df['timestamp_end'].apply(parse_greek_datetime)
            parsed_count = df['timestamp_end'].notna().sum()
            print(f"     - Successfully parsed: {parsed_count}/{len(df)} timestamps")
        
        if 'timestamp_start' in df.columns and 'timestamp_end' in df.columns:
            if 'duration_hours' not in df.columns:
                df['duration_hours'] = (df['timestamp_end'] - df['timestamp_start']).dt.total_seconds() / 3600
                # Remove negative durations (data errors)
                negative_durations = (df['duration_hours'] < 0).sum()
                if negative_durations > 0:
                    print(f"     - Warning: {negative_durations} alarms with negative duration (will be removed)")
                    df = df[df['duration_hours'] >= 0]
        
        if 'timestamp_start' in df.columns:
            df['date'] = df['timestamp_start'].dt.date
            df['year'] = df['timestamp_start'].dt.year
            df['month'] = df['timestamp_start'].dt.month
        
        # Remove rows where timestamp parsing failed
        initial_count = len(df)
        if 'timestamp_start' in df.columns:
            df = df[df['timestamp_start'].notna()]
        
        removed = initial_count - len(df)
        if removed > 0:
            print(f"   - Removed {removed} alarms with invalid timestamps")
        
        print(f"   - Processed {len(df):,} valid alarms")
        return df
    
    def create_summary_statistics(self, df, alarm_df=None):
        """Create summaries using corrected calculations."""
        print("\n- Creating summary statistics...")
        
        summaries = {}
        
        # Farm summary
        farm_summary = {
            'total_records': len(df),
            'date_range_start': df['timestamp'].min() if 'timestamp' in df.columns else None,
            'date_range_end': df['timestamp'].max() if 'timestamp' in df.columns else None,
            'turbines': df['turbine_id'].nunique() if 'turbine_id' in df.columns else 0,
        }
        
        if 'power_kw' in df.columns:
            farm_summary['avg_power_kw'] = df['power_kw'].mean()
            farm_summary['max_power_kw'] = df['power_kw'].max()
        
        if 'energy_kwh' in df.columns:
            farm_summary['total_energy_mwh'] = df['energy_kwh'].sum() / 1000
        
        summaries['farm'] = farm_summary
        
        # Turbine summaries
        if 'turbine_id' in df.columns:
            turbine_stats = []
            
            for turbine in sorted(df['turbine_id'].unique()):
                turbine_df = df[df['turbine_id'] == turbine]
                
                stats = {'turbine_id': turbine, 'records': len(turbine_df)}
                
                if 'power_kw' in turbine_df.columns:
                    stats['avg_power_kw'] = turbine_df['power_kw'].mean()
                    stats['max_power_kw'] = turbine_df['power_kw'].max()
                    stats['min_power_kw'] = turbine_df['power_kw'].min()
                    
                    RATED_CAPACITY_KW = 3000
                    stats['avg_capacity_factor_pct'] = (turbine_df['power_kw'].mean() / RATED_CAPACITY_KW) * 100
                    stats['availability_pct'] = (turbine_df['power_kw'] > 0).mean() * 100
                
                if 'energy_kwh' in turbine_df.columns:
                    stats['total_energy_mwh'] = turbine_df['energy_kwh'].sum() / 1000
                
                if 'wind_speed' in turbine_df.columns:
                    stats['avg_wind_speed'] = turbine_df['wind_speed'].mean()
                    stats['max_wind_speed'] = turbine_df['wind_speed'].max()
                
                if alarm_df is not None and 'turbine_id' in alarm_df.columns:
                    turbine_alarms = alarm_df[alarm_df['turbine_id'] == turbine]
                    stats['total_alarms'] = len(turbine_alarms)
                    if 'duration_hours' in turbine_alarms.columns:
                        stats['total_downtime_hours'] = turbine_alarms['duration_hours'].sum()
                
                turbine_stats.append(stats)
            
            summaries['turbines'] = pd.DataFrame(turbine_stats)
            print(f"   - Created {len(turbine_stats)} turbine summaries")
        
        return summaries
    
    def save_processed_data(self, scada_df, alarm_df, daily_df, summaries):
        """Save all processed data."""
        output_path = Path(self.config['output_dir'])
        report_path = Path(self.config['report_dir'])
        output_path.mkdir(parents=True, exist_ok=True)
        report_path.mkdir(parents=True, exist_ok=True)
        
        print(f"\n- Saving processed data...")
        output_config = self.config['output']
        
        if scada_df is not None:
            file_path = output_path / output_config['consolidated_file']
            scada_df.to_csv(file_path, index=False)
            print(f"   - {file_path.name} ({len(scada_df):,} rows)")
            if 'energy_kwh' in scada_df.columns:
                print(f"      - Contains energy_kwh (hourly)")
            if 'power_kw' in scada_df.columns:
                print(f"      - Contains power_kw (instantaneous)")
        
        if alarm_df is not None:
            file_path = output_path / output_config['alarm_file']
            alarm_df.to_csv(file_path, index=False)
            print(f"   - {file_path.name} ({len(alarm_df):,} rows)")
        
        if daily_df is not None:
            file_path = report_path / output_config['daily_aggregate_file']
            daily_df.to_csv(file_path, index=False)
            print(f"   - {file_path.name} ({len(daily_df):,} rows)")
            if 'daily_energy_kwh' in daily_df.columns:
                print(f"      - Contains daily_energy_kwh")
        
        if 'turbines' in summaries:
            file_path = report_path / output_config['turbine_summary_file']
            summaries['turbines'].to_csv(file_path, index=False)
            print(f"   - {file_path.name} ({len(summaries['turbines'])} turbines)")
        
        if 'farm' in summaries:
            import json
            file_path = report_path / 'wind_farm_summary.json'
            farm_summary = summaries['farm'].copy()
            for key, value in farm_summary.items():
                if isinstance(value, (pd.Timestamp, np.datetime64)):
                    farm_summary[key] = str(value)
            with open(file_path, 'w') as f:
                json.dump(farm_summary, f, indent=2, default=str)
            print(f"   - {file_path.name}")
        
        print("\n- All data saved with corrected energy calculations")


def process_wind_data(config):
    """Main processing function with cumulative power fix."""
    print("\n" + "="*80)
    print("WIND FARM DATA PROCESSING - WITH CUMULATIVE POWER FIX")
    print("="*80)
    print("\nNOTE: active_power is cumulative Wh → converting to hourly kWh")
    print("="*80)

    try:
        processor = WindDataProcessor(config)
        
        scada_df = processor.load_scada_files()
        if scada_df is None:
            return False
        
        scada_df = processor.reshape_scada_to_long_format(scada_df)
        if scada_df is None:
            return False
        
        scada_df = processor.clean_scada_data(scada_df)
        daily_df = processor.aggregate_to_daily(scada_df)
        
        alarm_df = processor.load_alarm_data()
        if alarm_df is not None:
            alarm_df = processor.process_alarm_data(alarm_df)
        
        summaries = processor.create_summary_statistics(scada_df, alarm_df)
        processor.save_processed_data(scada_df, alarm_df, daily_df, summaries)
        
        print("\n" + "="*80)
        print("- PROCESSING COMPLETE")
        print("="*80)
        print("\nGenerated files:")
        print("  - wind_farm_consolidated.csv (with energy_kwh, power_kw)")
        print("  - wind_farm_daily.csv (daily aggregates)")
        print("  - wind_farm_turbine_summary.csv (correct statistics)")
        print("="*80)
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False