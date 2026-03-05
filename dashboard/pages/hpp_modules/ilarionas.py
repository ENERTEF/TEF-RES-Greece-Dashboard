import streamlit as st
from datetime import datetime
from config import HPP_DATA_PATHS
from dashboard.utils.data_loader import load_data
from dashboard.tabs.hpp import ilarionas_specific, data_table, production
from dashboard.utils.filters import apply_sidebar_filters
from dashboard.utils.hpp_config import HPPConfig
from dashboard.utils.ui_components import (
    apply_custom_css,
    render_hpp_header,
    render_kpi_metrics,
    render_hpp_footer,
    render_sidebar_navigation
)

RES_SOURCE = 'ilarionas'

def render():
    """Render the Ilarionas HPP dashboard page."""
    hpp_info = HPPConfig.get_display_info(RES_SOURCE)
    
    # Render header
    render_hpp_header(
        title=hpp_info['title'],
        subtitle=hpp_info['subtitle']
    )

    # Load data
    df = load_data(HPP_DATA_PATHS[RES_SOURCE]['output'])
    
    if df is None:
        st.error("Failed to load Ilarionas data. Please check the data file.")
        st.stop()
    
    # Apply filters
    filtered_df = apply_sidebar_filters(df, RES_SOURCE)

    # Calculate ilarionas statistics
    stats = {}
    stats['avg_water_level'] = filtered_df['reservoir_water_level_m'].mean()
    stats['total_inflow'] = filtered_df['daily_natural_inflow_m3'].sum() / 1e6  # Convert to million m³
    stats['total_production_water'] = filtered_df['hpp_production_water_1000m3'].sum() / 1000  # Convert to million m³
    stats['total_overflow'] = filtered_df['overflow_1000m3'].sum() / 1000  # Convert to million m³

    # Render KPI metrics
    render_kpi_metrics(stats, hpp_info['kpi_config'])
    
    st.markdown("---")
    
    # Create monthly aggregation
    monthly_data = filtered_df.groupby(['year', 'month']).agg({
        'reservoir_water_level_m': 'mean',
        'avg_natural_inflow_m3s': 'mean',
        'daily_natural_inflow_m3': 'sum',
        'hpp_production_water_1000m3': 'sum',
        'small_hpp_production_water_m3': 'sum',
        'overflow_outflow_m3': 'sum',
        'overflow_1000m3': 'sum'
    }).reset_index()
    monthly_data['year_month'] = monthly_data['year'].astype(str) + '-' + monthly_data['month'].astype(str).str.zfill(2)
    
    # Create tabs
    tab_names = ["Data", "Reservoir Level", "Inflow Analysis", "Water Production", "Water Balance"]
    tabs = st.tabs(tab_names)
    
    with tabs[0]:
        data_table.render_data_table_tab(filtered_df)
    
    with tabs[1]:
        ilarionas_specific.render_reservoir_tab(filtered_df, monthly_data)
    
    with tabs[2]:
        ilarionas_specific.render_inflow_tab(filtered_df, monthly_data)
    
    with tabs[3]:
        production.render_production_tab(filtered_df, monthly_data, RES_SOURCE)
    
    with tabs[4]:
        ilarionas_specific.render_balance_tab(filtered_df, monthly_data)
    
    # Render footer
    years = sorted(filtered_df['year'].unique())
    render_hpp_footer(
        plant_name=hpp_info['full_name'],
        plant_type=hpp_info['plant_type'],
        years_range=(years[0] if years else 'N/A', years[-1] if years else 'N/A'),
        total_records=len(filtered_df)
    )
