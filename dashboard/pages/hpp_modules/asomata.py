import streamlit as st
from config import HPP_DATA_PATHS
from dashboard.utils.data_loader import load_data
from dashboard.utils.calculations import calculate_statistics, create_monthly_aggregation, calculate_asomata_inflow
from dashboard.tabs.hpp import production, units, efficiency, water_management, data_table
from dashboard.utils.filters import apply_sidebar_filters
from dashboard.utils.hpp_config import HPPConfig
from dashboard.utils.ui_components import (
    render_hpp_header,
    render_kpi_metrics,
    render_hpp_footer
)

RES_SOURCE = 'asomata'

def render():
    """Render the Asomata HPP dashboard page."""
    hpp_info = HPPConfig.get_display_info(RES_SOURCE)

    # Render header
    render_hpp_header(
        title=hpp_info['title'],
        subtitle=hpp_info['subtitle']
    )
    
    # Load data
    df = load_data(HPP_DATA_PATHS[RES_SOURCE]['output'])
    
    if df is None:
        st.error("Failed to load Asomata data. Please check the data file.")
        st.stop()
    
    # Apply filters
    filtered_df = apply_sidebar_filters(df, RES_SOURCE)
    
    # Calculate statistics
    stats = calculate_statistics(filtered_df)

    # Render KPI metrics
    render_kpi_metrics(stats, hpp_info['kpi_config'])
    
    st.markdown("---")
    
    # Prepare data for visualizations
    monthly_data = create_monthly_aggregation(filtered_df)
    monthly_data = calculate_asomata_inflow(monthly_data)
    filtered_df = calculate_asomata_inflow(filtered_df)
    
    # Create tabs
    tab_names = ["Data", "Production", "Water Management", "Units & Operations", "Efficiency"]
    tabs = st.tabs(tab_names)
    
    with tabs[0]:
        data_table.render_data_table_tab(filtered_df)
    
    with tabs[1]:
        production.render_production_tab(filtered_df, monthly_data, RES_SOURCE)
    
    with tabs[2]:
        water_management.render_water_management_tab(filtered_df, monthly_data)
    
    with tabs[3]:
        units.render_units_tab(filtered_df, monthly_data, RES_SOURCE)
    
    with tabs[4]:
        efficiency.render_efficiency_tab(filtered_df, monthly_data)

    # Render footer
    years = sorted(filtered_df['year'].unique())
    render_hpp_footer(
        plant_name=hpp_info['full_name'],
        plant_type=hpp_info['plant_type'],
        years_range=(years[0] if years else 'N/A', years[-1] if years else 'N/A'),
        total_records=len(filtered_df)
    )
