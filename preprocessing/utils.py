import os
from pathlib import Path
from config import REPORT_DIR
from preprocessing.hpp import HPPDataProcessor

def generate_hpp_summary_stats(df, report_file, hpp_name, config):
    """
    Generate and save summary statistics for an HPP.
    
    Args:
        df (pandas.DataFrame): Consolidated data
        report_file (str): Path to save the report
        hpp_name (str): Name of the HPP
        config (dict): HPP configuration
    """
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("="*80 + "\n")
        f.write(f"{hpp_name.upper()} HYDROELECTRIC POWER STATION - DATA SUMMARY\n")
        f.write("="*80 + "\n\n")
        
        # HPP Configuration
        f.write(f"HPP Configuration:\n")
        f.write(f"  Number of units: {config['num_units']}\n")
        f.write(f"  Unit names: {', '.join([u.replace('_', ' ').upper() for u in config['unit_names']])}\n")
        f.write(f"  Has reservoir: {config['has_reservoir']}\n")
        f.write(f"  Has regulating lake: {config['has_regulating_lake']}\n")
        f.write(f"  File format: {config.get('file_format', 'standard')}\n\n")
        
        # Dataset Information
        f.write(f"Dataset Information:\n")
        f.write(f"  Total records: {len(df):,}\n")
        f.write(f"  Date range: {df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}\n")
        f.write(f"  Number of years: {df['year'].nunique()}\n")
        f.write(f"  Years covered: {sorted(df['year'].unique().tolist())}\n\n")
        
        # Production statistics (if available)
        prod_cols = [c for c in ['production_hpp_total_mwh', 'net_production_mwh', 'peak_mw'] 
                     if c in df.columns]
        if prod_cols:
            f.write("="*80 + "\n")
            f.write("PRODUCTION STATISTICS\n")
            f.write("="*80 + "\n")
            f.write(df[prod_cols].describe().to_string())
            f.write("\n\n")
        
        # Water management statistics (if available)
        water_cols = [c for c in df.columns 
                     if 'water' in c.lower() or 'reservoir' in c.lower() or 'inflow' in c.lower()]
        if water_cols:
            f.write("="*80 + "\n")
            f.write("WATER MANAGEMENT STATISTICS\n")
            f.write("="*80 + "\n")
            # Select numeric columns only
            water_numeric = df[water_cols].select_dtypes(include=['float64', 'int64']).columns.tolist()
            if water_numeric:
                f.write(df[water_numeric[:5]].describe().to_string())  # Show first 5
            f.write("\n\n")
        
        # Missing data analysis
        f.write("="*80 + "\n")
        f.write("MISSING DATA ANALYSIS\n")
        f.write("="*80 + "\n")
        missing = df.isnull().sum()
        missing_pct = (missing / len(df) * 100).round(2)
        missing_df = df.isnull().sum().to_frame('Missing Count')
        missing_df['Missing %'] = missing_pct
        f.write(missing_df[missing_df['Missing Count'] > 0].sort_values('Missing Count', ascending=False).to_string())
        f.write("\n\n")
        
        # Yearly summary
        f.write("="*80 + "\n")
        f.write("YEARLY SUMMARY\n")
        f.write("="*80 + "\n")
        
        # Build aggregation dict based on available columns
        agg_dict = {}
        if 'production_hpp_total_mwh' in df.columns:
            agg_dict['production_hpp_total_mwh'] = ['sum', 'mean', 'count']
        if 'net_production_mwh' in df.columns:
            agg_dict['net_production_mwh'] = 'sum'
        if 'peak_mw' in df.columns:
            agg_dict['peak_mw'] = 'max'
        if 'hpp_production_water_1000m3' in df.columns:
            agg_dict['hpp_production_water_1000m3'] = 'sum'
        if 'reservoir_water_level_m' in df.columns:
            agg_dict['reservoir_water_level_m'] = ['mean', 'min', 'max']
        
        if agg_dict:
            yearly = df.groupby('year').agg(agg_dict).round(2)
            f.write(yearly.to_string())
        f.write("\n\n")
        
    print(f"Summary statistics saved to: {report_file}")


def process_hpp(hpp_name, hpp_config, data_paths):
    """
    Process a single HPP using the HPPDataProcessor class.
    
    Args:
        hpp_name (str): Name of the HPP
        hpp_config (dict): HPP configuration
        data_paths (dict): Input/output paths for this HPP
    
    Returns:
        bool: True if processing was successful, False otherwise
    """
    print("\n" + "="*80)
    print(f"PROCESSING: {hpp_name.upper()}")
    print("="*80)
    print()
    
    # Create processor instance
    processor = HPPDataProcessor(hpp_name, hpp_config)
    
    # Display processor info
    info = processor.get_info()
    print(f"HPP Info:")
    print(f"  Units: {info['num_units']} ({', '.join(info['unit_names'])})")
    print(f"  Format: {info['file_format']}")
    print(f"  Reservoir: {info['has_reservoir']}")
    print()
    
    # Consolidate data
    df = processor.consolidate_data(data_paths['input'])
    
    if df is not None:
        # Save to CSV
        output_file = data_paths['output']
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_file, index=False, encoding='utf-8')
        
        print("\n" + "="*60)
        print(f"DATA CONSOLIDATION COMPLETE - {hpp_name.upper()}")
        print("="*60)
        print(f"\nTotal records: {len(df):,}")
        print(f"Date range: {df['date'].min()} to {df['date'].max()}")
        print(f"Output saved to: {output_file}")
        
        print(f"\nDataset shape: {df.shape[0]} rows × {df.shape[1]} columns")
        
        # Show sample data based on available columns
        display_cols = ['date']
        for col in ['production_hpp_total_mwh', 'peak_mw', 'net_production_mwh', 
                    'reservoir_water_level_m', 'hpp_production_water_1000m3']:
            if col in df.columns:
                display_cols.append(col)
        
        print("\nFirst 3 rows:")
        print(df.head(3)[display_cols[:5]].to_string())
        
        # Generate summary statistics
        report_file = os.path.join(REPORT_DIR, data_paths['type'], f'{hpp_name}.txt')
        Path(report_file).parent.mkdir(parents=True, exist_ok=True)
        generate_hpp_summary_stats(df, report_file, hpp_name, hpp_config)
        
        print(f"\n  Done. The dataset for {hpp_name.capitalize()} is ready.")
        return True
        
    else:
        print(f"\n  Failed to consolidate data for {hpp_name}. Check the error messages above.")
        return False
