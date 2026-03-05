
MONTH_NAMES = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
               'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

def calculate_statistics(df):
    """Calculate key statistics from the data."""
    years_span = (df['date'].max() - df['date'].min()).days / 365.25
    
    stats = {
        'total_production': df['production_hpp_total_mwh'].sum() / 1000,
        'avg_daily_production': df['production_hpp_total_mwh'].mean(),
        'avg_yearly_production': (df['production_hpp_total_mwh'].sum() / 1000) / years_span if years_span > 0 else 0,
        'avg_peak': df['peak_mw'].mean(),
        'avg_efficiency': df['turbine_efficiency_pct'].mean(),
        'avg_water_level': df['reservoir_water_level_m'].mean(),
        'total_records': len(df),
        'date_range': (df['date'].min(), df['date'].max())
    }
    return stats

def create_monthly_aggregation(df):
    """Aggregate data by month."""
    df['year_month'] = df['date'].dt.to_period('M').astype(str)
    
    # Build aggregation dict dynamically based on available columns
    agg_dict = {
        'production_hpp_total_mwh': 'sum',
        'production_unit_i_mwh': 'sum',
        'production_unit_ii_mwh': 'sum',
        'net_production_mwh': 'sum',
        'reservoir_water_level_m': 'mean',
        'reservoir_water_content_1000m3': 'mean',
        'regulating_lake_water_level_m': 'mean',
        'regulating_lake_water_content_1000m3': 'mean',
        'turbine_efficiency_pct': 'mean',
        'production_water_consumption_1000m3': 'sum',
        'catchment_water_inflow_1000m3': 'sum',
        'water_saved_in_lake_1000m3': 'sum',
        'specific_consumption': 'mean',
        'peak_mw': 'max',
        'hours_operation_unit_i': 'mean',
        'hours_operation_unit_ii': 'mean',
        'aux_consumption_unit_i_mwh': 'sum',
        'aux_consumption_unit_ii_mwh': 'sum',
        'aux_consumption_grid_mwh': 'sum',
        'starts_unit_i': 'sum',
        'starts_unit_ii': 'sum',
        'sfikia_production_water_1000m3': 'sum',
        'sfikia_pumped_upstream_1000m3': 'sum',
        'lake_natural_inflow_1000m3': 'sum',
        'lake_losses_1000m3': 'sum'
    }
    
    # Add optional columns if they exist
    optional_cols = {
        'production_unit_iii_mwh': 'sum',
        'hours_operation_unit_iii': 'mean',
        'aux_consumption_unit_iii_mwh': 'sum',
        'starts_unit_iii': 'sum'
    }
    
    for col, agg_func in optional_cols.items():
        if col in df.columns:
            agg_dict[col] = agg_func
    
    # Only include columns that exist in the dataframe
    agg_dict = {col: agg for col, agg in agg_dict.items() if col in df.columns}
    
    monthly = df.groupby('year_month').agg(agg_dict).reset_index()
    
    return monthly

def calculate_asomata_inflow(df):
    """Calculate Asomata inflow."""
    df['asomata_inflow_1000m3'] = (
        df['water_saved_in_lake_1000m3'] + 
        df['production_water_consumption_1000m3']
    )
    return df
