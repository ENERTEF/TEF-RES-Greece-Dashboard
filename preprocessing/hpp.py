"""
HPP Data Processor - Class-based architecture for hydroelectric power plant data processing.

This module provides a unified interface for processing data from different HPP configurations,
handling various file formats and data structures through a single HPPDataProcessor class.
"""

import os
import xlrd
import pandas as pd
from pathlib import Path
from datetime import datetime


class HPPDataProcessor:
    """
    Generic processor for Hydroelectric Power Plant (HPP) data.
    
    Handles multiple file formats and data structures through configuration-driven parsing.
    Supports both standard monthly .xls files and multi-sheet .xlsx formats.
    
    Attributes:
        hpp_name (str): Name of the HPP (e.g., 'asomata', 'makrochori', 'ilarionas')
        config (dict): Configuration dictionary containing parsing parameters
        col_map (dict): Column mapping from configuration
    """
    
    def __init__(self, hpp_name, config):
        """
        Initialize the HPP data processor.
        
        Args:
            hpp_name (str): Name of the HPP
            config (dict): HPP configuration dictionary containing:
                - num_units: Number of generating units
                - unit_names: List of unit names
                - file_format: File format type ('xls' or 'multi_sheet_xlsx')
                - column_mapping: Dictionary mapping data fields to column indices
                - has_reservoir, has_regulating_lake, has_sfikia: Feature flags
        """
        self.hpp_name = hpp_name
        self.config = config
        self.col_map = config['column_mapping']
        
        # Greek month names mapping
        self.month_names_capital = {
            'ΙΑΝΟΥΑΡΙΟΣ': 1, 'ΦΕΒΡΟΥΑΡΙΟΣ': 2, 'ΜΑΡΤΙΟΣ': 3,
            'ΑΠΡΙΛΙΟΣ': 4, 'ΜΑΙΟΣ': 5, 'ΙΟΥΝΙΟΣ': 6,
            'ΙΟΥΛΙΟΣ': 7, 'ΑΥΓΟΥΣΤΟΣ': 8, 'ΣΕΠΤΕΜΒΡΙΟΣ': 9,
            'ΟΚΤΩΒΡΙΟΣ': 10, 'ΝΟΕΜΒΡΙΟΣ': 11, 'ΔΕΚΕΜΒΡΙΟΣ': 12
        }
        self.month_names = {
            'Ιανουάριος': 1, 'Φεβρουάριος': 2, 'Μάρτιος': 3,
            'Απρίλιος': 4, 'Μάιος': 5, 'Ιούνιος': 6,
            'Ιούλιος': 7, 'Αύγουστος': 8, 'Σεπτέμβριος': 9,
            'Οκτώβριος': 10, 'Νοέμβριος': 11, 'Δεκέμβριος': 12
        }
    
    def parse_file(self, filepath, year=None):
        """
        Route to appropriate parser based on file format.
        
        Args:
            filepath (str): Path to the Excel file
            year (int, optional): Year of the data (not used for multi-sheet formats)
        
        Returns:
            pandas.DataFrame: Parsed data with standardized columns, or None if parsing fails
        """
        file_format = self.config.get('file_format', 'xls')
        
        if file_format == 'multi_sheet_xlsx':
            return self._parse_multi_sheet_xlsx(filepath)
        else:
            return self._parse_standard_xls(filepath, year)
    
    def _parse_multi_sheet_xlsx(self, filepath):
        """
        Parse multi-sheet .xlsx format where each sheet represents a year
        and months are arranged as side-by-side columns (Ilarionas format).
        Multiple pairs of months are stacked vertically.
        
        Args:
            filepath (str): Path to the .xlsx file
        
        Returns:
            pandas.DataFrame: Parsed data or None if parsing fails
        """
        try:
            # Read the Excel file
            xl_file = pd.ExcelFile(filepath)
            all_records = []
            
            # Process each sheet (each sheet is a year)
            for sheet_name in xl_file.sheet_names:
                # Skip info sheets
                if sheet_name.lower() == 'info' or not sheet_name.isdigit():
                    continue
                
                try:
                    year = int(sheet_name)
                except:
                    continue
                
                df = pd.read_excel(filepath, sheet_name=sheet_name, header=None)
                
                # Month header rows appear at indices: 1, 37, 73, 109, 145, 181 (starting counting from 0)
                # Pattern: first at 1, then every 36 rows (1 + 36*n where n=0,1,2,3,4,5)
                month_header_rows = [1 + (36 * i) for i in range(6)]
                
                # Process each section (pair of months)
                for month_row_idx in month_header_rows:
                    # Check if this row exists in the dataframe
                    if month_row_idx >= df.shape[0]:
                        break
                    
                    month_cols = []
                    
                    # Find month headers in this row
                    for col_idx in range(df.shape[1]):
                        cell_value = df.iloc[month_row_idx, col_idx]
                        if pd.notna(cell_value) and isinstance(cell_value, str):
                            month_name = cell_value.strip().upper()
                            if month_name in self.month_names_capital:
                                month_cols.append((col_idx, self.month_names_capital[month_name]))
                    
                    # Data starts 3 rows after the month header
                    data_start_row = month_row_idx + 3
                    
                    # Process each month column in this section
                    for col_offset, month in month_cols:
                        # Read up to 31 days
                        for row_idx in range(data_start_row, min(data_start_row + 31, df.shape[0])):
                            try:
                                # Get day number
                                day = df.iloc[row_idx, col_offset + self.col_map['day']]
                                
                                if pd.isna(day) or not isinstance(day, (int, float)) or day < 1 or day > 31:
                                    continue
                                
                                day = int(day)
                                
                                # Create date and validate
                                try:
                                    date_str = f"{year}-{month:02d}-{day:02d}"
                                    datetime.strptime(date_str, '%Y-%m-%d')
                                except ValueError:
                                    continue
                                
                                # Extract data for this day
                                record = self._extract_multi_sheet_record(
                                    df, row_idx, year, month, day, date_str, col_offset
                                )
                                
                                all_records.append(record)
                                
                            except Exception as e:
                                continue
            
            if all_records:
                return pd.DataFrame(all_records)
            else:
                return None
                
        except Exception as e:
            print(f"  Error processing {filepath}: {str(e)}")
            return None
    
    def _extract_multi_sheet_record(self, df, row_idx, year, month, day, date_str, col_offset):
        """
        Extract a single record from multi-sheet format.
        
        Args:
            df (pandas.DataFrame): The sheet data
            row_idx (int): Row index
            year (int): Year
            month (int): Month
            day (int): Day
            date_str (str): Date string
            col_offset (int): Column offset for this month
        
        Returns:
            dict: Record dictionary with extracted values
        """
        record = {
            'hpp_name': self.hpp_name,
            'year': year,
            'month': month,
            'day': day,
            'date': date_str,
        }
        
        # Extract all mapped columns
        row_list = df.iloc[row_idx].tolist()
        
        for field_name, col_idx in self.col_map.items():
            if field_name == 'day':
                continue  # Already handled
            
            # Map field names to output column names
            output_name = self._map_field_name(field_name)
            record[output_name] = self._get_column_value(row_list, col_offset + col_idx)
        
        return record
    
    def _parse_standard_xls(self, filepath, year):
        """
        Parse standard .xls format with one month per file (Asomata, Makrochori format).
        
        Args:
            filepath (str): Path to the .xls file
            year (int): Year of the data
        
        Returns:
            pandas.DataFrame: Parsed data or None if parsing fails
        """
        try:
            # Read the Excel file
            workbook = xlrd.open_workbook(filepath, formatting_info=False)
            sheet = workbook.sheet_by_index(0)
            
            # Extract month from filename
            filename = os.path.basename(filepath)
            month = self._parse_greek_month_from_filename(filename)
            
            if month is None:
                print(f"  Warning: Could not extract month from {filename}")
                return None
            
            # Find where data starts
            data_start_row = self._find_data_start_row(sheet)
            
            if data_start_row is None:
                print(f"  Warning: Could not find data start in {filename}")
                return None
            
            records = []
            
            # Read data rows (typically days 1-31)
            for row_idx in range(data_start_row, min(data_start_row + 35, sheet.nrows)):
                try:
                    row_vals = sheet.row_values(row_idx)
                    
                    # First column should be day number
                    day = row_vals[0] if row_vals else None
                    
                    # Skip if not a valid day
                    if not isinstance(day, (int, float)) or day < 1 or day > 31:
                        continue
                    
                    day = int(day)
                    
                    # Create date string and validate
                    try:
                        date_str = f"{year}-{month:02d}-{day:02d}"
                        datetime.strptime(date_str, '%Y-%m-%d')
                    except ValueError:
                        # Invalid date (e.g., Feb 30), skip
                        continue
                    
                    # Extract record
                    record = self._extract_standard_record(row_vals, year, month, day, date_str)
                    records.append(record)
                    
                except Exception as e:
                    # Skip problematic rows
                    continue
            
            if records:
                return pd.DataFrame(records)
            else:
                return None
                
        except Exception as e:
            print(f"  Error processing {filepath}: {str(e)}")
            return None
    
    def _extract_standard_record(self, row_vals, year, month, day, date_str):
        """
        Extract a single record from standard .xls format.
        
        Args:
            row_vals (list): Row values from Excel
            year (int): Year
            month (int): Month
            day (int): Day
            date_str (str): Date string
        
        Returns:
            dict: Record dictionary with extracted values
        """
        record = {
            'hpp_name': self.hpp_name,
            'year': year,
            'month': month,
            'day': day,
            'date': date_str,
        }
        
        # Parse production data
        self._parse_production_data(record, row_vals)
        
        # Parse auxiliary consumption
        self._parse_auxiliary_consumption(record, row_vals)
        
        # Parse operational data
        self._parse_operational_data(record, row_vals)
        
        # Parse downtime data
        self._parse_downtime_data(record, row_vals)
        
        # Parse starts data
        self._parse_starts_data(record, row_vals)
        
        # Parse water-related data
        self._parse_water_data(record, row_vals)
        
        return record
    
    def _parse_production_data(self, record, row_vals):
        """Parse production data based on number of units."""
        prod_cols = self.col_map.get('production', [])
        
        if self.config['num_units'] == 2:
            record['production_unit_i_mwh'] = self._get_column_value(row_vals, prod_cols[0])
            record['production_unit_ii_mwh'] = self._get_column_value(row_vals, prod_cols[1])
            record['production_hpp_total_mwh'] = self._get_column_value(row_vals, prod_cols[2])
        elif self.config['num_units'] == 3:
            record['production_unit_i_mwh'] = self._get_column_value(row_vals, prod_cols[0])
            record['production_unit_ii_mwh'] = self._get_column_value(row_vals, prod_cols[1])
            record['production_unit_iii_mwh'] = self._get_column_value(row_vals, prod_cols[2])
            record['production_hpp_total_mwh'] = self._get_column_value(row_vals, prod_cols[3])
    
    def _parse_auxiliary_consumption(self, record, row_vals):
        """Parse auxiliary consumption data if available."""
        if 'aux_consumption' in self.col_map and self.config['num_units'] == 2:
            aux_cols = self.col_map['aux_consumption']
            record['aux_consumption_unit_i_mwh'] = self._get_column_value(row_vals, aux_cols[0])
            record['aux_consumption_unit_ii_mwh'] = self._get_column_value(row_vals, aux_cols[1])
            record['aux_consumption_grid_mwh'] = self._get_column_value(row_vals, aux_cols[2])
    
    def _parse_operational_data(self, record, row_vals):
        """Parse operational data (net production, peak, hours)."""
        record['net_production_mwh'] = self._get_column_value(row_vals, self.col_map.get('net_production'))
        record['peak_mw'] = self._get_column_value(row_vals, self.col_map.get('peak_mw'))
        
        # Hours of operation
        hours_cols = self.col_map.get('hours_operation', [])
        for idx, unit_name in enumerate(self.config['unit_names']):
            if idx < len(hours_cols):
                record[f'hours_operation_{unit_name}'] = self._get_column_value(row_vals, hours_cols[idx])
    
    def _parse_downtime_data(self, record, row_vals):
        """Parse downtime data for all units."""
        if 'downtime' in self.col_map:
            downtime_map = self.col_map['downtime']
            for unit_name in self.config['unit_names']:
                if unit_name in downtime_map:
                    dt_cols = downtime_map[unit_name]
                    if len(dt_cols) >= 4:
                        record[f'downtime_{unit_name}_maintenance_plant'] = self._get_column_value(row_vals, dt_cols[0])
                        record[f'downtime_{unit_name}_maintenance_outside'] = self._get_column_value(row_vals, dt_cols[1])
                        record[f'downtime_{unit_name}_failure_plant'] = self._get_column_value(row_vals, dt_cols[2])
                        record[f'downtime_{unit_name}_failure_outside'] = self._get_column_value(row_vals, dt_cols[3])
    
    def _parse_starts_data(self, record, row_vals):
        """Parse number of starts for all units."""
        if 'starts' in self.col_map:
            starts_cols = self.col_map['starts']
            for idx, unit_name in enumerate(self.config['unit_names']):
                if idx < len(starts_cols):
                    record[f'starts_{unit_name}'] = self._get_column_value(row_vals, starts_cols[idx])
    
    def _parse_water_data(self, record, row_vals):
        """Parse all water-related data (reservoir, lake, flow, etc.)."""
        # Reservoir data
        if self.config['has_reservoir'] and 'reservoir' in self.col_map:
            res_cols = self.col_map['reservoir']
            record['reservoir_water_level_m'] = self._get_column_value(row_vals, res_cols[0])
            record['reservoir_water_content_1000m3'] = self._get_column_value(row_vals, res_cols[1])
        
        # Regulating lake data
        if self.config['has_regulating_lake'] and 'regulating_lake' in self.col_map:
            lake_cols = self.col_map['regulating_lake']
            record['regulating_lake_water_level_m'] = self._get_column_value(row_vals, lake_cols[0])
            record['regulating_lake_water_content_1000m3'] = self._get_column_value(row_vals, lake_cols[1])
        
        # Water management
        if 'water_management' in self.col_map:
            wm_cols = self.col_map['water_management']
            if len(wm_cols) >= 5:
                record['water_saved_in_lake_1000m3'] = self._get_column_value(row_vals, wm_cols[0])
                record['catchment_water_inflow_1000m3'] = self._get_column_value(row_vals, wm_cols[1])
                record['production_water_consumption_1000m3'] = self._get_column_value(row_vals, wm_cols[2])
                record['specific_consumption'] = self._get_column_value(row_vals, wm_cols[3])
                record['turbine_efficiency_pct'] = self._get_column_value(row_vals, wm_cols[4])
        
        # Sfikia data
        if self.config['has_sfikia'] and 'sfikia' in self.col_map:
            sfk_cols = self.col_map['sfikia']
            if len(sfk_cols) >= 4:
                record['sfikia_production_water_1000m3'] = self._get_column_value(row_vals, sfk_cols[0])
                record['sfikia_pumped_upstream_1000m3'] = self._get_column_value(row_vals, sfk_cols[1])
                record['lake_natural_inflow_1000m3'] = self._get_column_value(row_vals, sfk_cols[2])
                record['lake_losses_1000m3'] = self._get_column_value(row_vals, sfk_cols[3])
        
        # Additional metrics
        if 'additional' in self.col_map:
            add_cols = self.col_map['additional']
            if len(add_cols) >= 2:
                record['regulating_lake_water_flow_m3s'] = self._get_column_value(row_vals, add_cols[0])
                record['regulating_lake_total_water_1000m3'] = self._get_column_value(row_vals, add_cols[1])
        
        # Water levels (Makrochori specific)
        if 'water_levels' in self.col_map:
            wl_cols = self.col_map['water_levels']
            if len(wl_cols) >= 3:
                record['upstream_water_level_m'] = self._get_column_value(row_vals, wl_cols[0])
                record['downstream_water_level_m'] = self._get_column_value(row_vals, wl_cols[1])
                record['net_head_m'] = self._get_column_value(row_vals, wl_cols[2])
        
        # Flow data (Makrochori specific)
        if 'flow_data' in self.col_map:
            flow_cols = self.col_map['flow_data']
            if len(flow_cols) >= 4:
                record['average_flow_m3s'] = self._get_column_value(row_vals, flow_cols[0])
                record['min_flow_m3s'] = self._get_column_value(row_vals, flow_cols[1])
                record['max_flow_m3s'] = self._get_column_value(row_vals, flow_cols[2])
                record['total_volume_1000m3'] = self._get_column_value(row_vals, flow_cols[3])
    
    def consolidate_data(self, input_path):
        """
        Consolidate all data files for this HPP into a single DataFrame.
        
        Args:
            input_path (str or Path): Path to the input data directory
        
        Returns:
            pandas.DataFrame: Consolidated data with all records, or None if no data found
        """
        all_data = []
        input_data_path = Path(input_path)
        
        if not input_data_path.exists():
            print(f"Error: Path {input_data_path} does not exist!")
            return None
        
        file_format = self.config.get('file_format', 'xls')
        has_original_data_folder = self.config.get('has_original_data_folder', True)
        
        # Special handling for multi-sheet xlsx format
        if file_format == 'multi_sheet_xlsx':
            all_data = self._consolidate_multi_sheet_files(input_data_path)
        else:
            all_data = self._consolidate_standard_files(input_data_path, has_original_data_folder)
        
        # Combine all dataframes
        if all_data:
            print("="*60)
            print("Combining all data...")
            combined_df = pd.concat(all_data, ignore_index=True)
            
            # Convert date to datetime
            combined_df['date'] = pd.to_datetime(combined_df['date'])
            
            # Sort by date
            combined_df = combined_df.sort_values('date').reset_index(drop=True)
            
            # Add derived features
            combined_df = self.add_derived_features(combined_df)
            
            return combined_df
        else:
            print("\nNo data was extracted!")
            return None
    
    def _consolidate_multi_sheet_files(self, input_path):
        """Consolidate multi-sheet .xlsx files."""
        all_data = []
        xlsx_files = sorted(list(input_path.glob('*.xlsx')))
        print(f"Found {len(xlsx_files)} .xlsx files\n")
        
        for xlsx_file in xlsx_files:
            print(f"Processing file: {xlsx_file.name}...")
            df = self.parse_file(str(xlsx_file), None)
            
            if df is not None and not df.empty:
                all_data.append(df)
                print(f"  Extracted {len(df)} total records\n")
        
        return all_data
    
    def _consolidate_standard_files(self, input_path, has_original_data_folder):
        """Consolidate standard monthly .xls files organized by year folders."""
        all_data = []
        
        # Find year folders (support both "ΕΤΟΣ YYYY" and "YYYY" formats)
        year_folders = sorted([f for f in input_path.glob('ΕΤΟΣ *')])
        if not year_folders:
            year_folders = sorted([f for f in input_path.iterdir() if f.is_dir() and f.name.isdigit()])
        
        print(f"Found {len(year_folders)} year folders\n")
        
        for year_folder in year_folders:
            # Extract year from folder name
            year_str = year_folder.name.split()[-1]
            try:
                year = int(year_str)
            except:
                print(f"Warning: Could not extract year from {year_folder.name}")
                continue
            
            print(f"Processing year {year}...")
            
            # Determine data path
            if has_original_data_folder:
                data_path = year_folder / 'Original Data'
                if not data_path.exists():
                    print(f"  Warning: No 'Original Data' folder found for {year}")
                    continue
            else:
                data_path = year_folder
            
            # Process all .xls files
            xls_files = sorted(list(data_path.glob('*.xls')))
            print(f"  Found {len(xls_files)} .xls files")
            
            year_records = 0
            for xls_file in xls_files:
                df = self.parse_file(str(xls_file), year)
                
                if df is not None and not df.empty:
                    all_data.append(df)
                    year_records += len(df)
            
            print(f"  Extracted {year_records} total records for {year}\n")
        
        return all_data
    
    def add_derived_features(self, df):
        """
        Add derived temporal and production features to the DataFrame.
        
        Args:
            df (pandas.DataFrame): Input DataFrame with base columns
        
        Returns:
            pandas.DataFrame: DataFrame with added derived features
        """
        # Temporal features
        df['day_of_week'] = df['date'].dt.dayofweek
        df['day_name'] = df['date'].dt.day_name()
        df['day_of_year'] = df['date'].dt.dayofyear
        df['week_of_year'] = df['date'].dt.isocalendar().week
        df['quarter'] = df['date'].dt.quarter
        df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
        
        # Production features (only if production data exists)
        if 'production_hpp_total_mwh' in df.columns:
            # Total hours of operation
            hours_cols = [f'hours_operation_{unit}' for unit in self.config['unit_names'] 
                         if f'hours_operation_{unit}' in df.columns]
            if hours_cols:
                df['total_hours_operation'] = df[hours_cols].fillna(0).sum(axis=1)
            
            # Total auxiliary consumption
            if self.config['num_units'] == 2 and 'aux_consumption_unit_i_mwh' in df.columns:
                df['total_aux_consumption'] = (
                    df['aux_consumption_unit_i_mwh'].fillna(0) + 
                    df['aux_consumption_unit_ii_mwh'].fillna(0) +
                    df['aux_consumption_grid_mwh'].fillna(0)
                )
            
            # Capacity factor
            if 'peak_mw' in df.columns:
                df['capacity_factor'] = (
                    df['production_hpp_total_mwh'] / 
                    (df['peak_mw'] * 24) * 100
                ).round(2)
        
        return df
    
    # Helper methods
    
    def _parse_greek_month_from_filename(self, filename):
        """Extract month number from Greek month name in filename."""
        for greek_month, month_num in self.month_names.items():
            if greek_month in filename:
                return month_num
        return None
    
    def _find_data_start_row(self, sheet):
        """Find the row where daily data starts (first valid day number in column 0)."""
        for i in range(sheet.nrows):
            try:
                val = sheet.cell_value(i, 0)
                if isinstance(val, (int, float)) and val > 0 and val <= 31:
                    return i
            except:
                continue
        return None
    
    def _get_column_value(self, row_vals, col_idx):
        """Safely extract and convert column value to float."""
        try:
            if col_idx is None or col_idx >= len(row_vals):
                return None
            value = row_vals[col_idx]
            if value is None or value == '':
                return None
            return float(value)
        except (ValueError, TypeError):
            return None
    
    def _map_field_name(self, field_name):
        """Map internal field names to output column names for multi-sheet format."""
        field_mapping = {
            'water_level': 'reservoir_water_level_m',
            'avg_natural_inflow': 'avg_natural_inflow_m3s',
            'daily_natural_inflow': 'daily_natural_inflow_m3',
            'hpp_production_water': 'hpp_production_water_1000m3',
            'small_hpp_production_water': 'small_hpp_production_water_m3',
            'overflow_outflow': 'overflow_outflow_m3',
            'overflow': 'overflow_1000m3',
        }
        return field_mapping.get(field_name, field_name)
    
    def get_info(self):
        """
        Get processor information.
        
        Returns:
            dict: Dictionary containing processor configuration info
        """
        return {
            'hpp_name': self.hpp_name,
            'num_units': self.config['num_units'],
            'unit_names': self.config['unit_names'],
            'file_format': self.config.get('file_format', 'xls'),
            'has_reservoir': self.config.get('has_reservoir', False),
            'has_regulating_lake': self.config.get('has_regulating_lake', False),
            'has_sfikia': self.config.get('has_sfikia', False),
        }
