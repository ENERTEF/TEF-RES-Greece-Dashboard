import streamlit as st
from config import HPP_DATA_PATHS
from dashboard.utils.data_loader import load_data
from dashboard.utils.calculations import MONTH_NAMES
from dashboard.tabs.hpp import production, units, makrochori_specific, data_table
from dashboard.utils.filters import apply_sidebar_filters
from dashboard.utils.hpp_config import HPPConfig
from dashboard.utils.ui_components import (
    render_hpp_header,
    render_kpi_metrics,
    render_hpp_footer
)

RES_SOURCE = 'makrochori'

def render():
    """Render the Macrochori HPP dashboard page."""

    hpp_info = HPPConfig.get_display_info(RES_SOURCE)
    
    # Render header
    render_hpp_header(
        title=hpp_info['title'],
        subtitle=hpp_info['subtitle']
    )

    # Load data
    df = load_data(HPP_DATA_PATHS[RES_SOURCE]['output'])

    if df is None:
        st.error("Failed to load Makrochori data. Please check the data file.")
        st.stop()

    # Apply filters
    filtered_df = apply_sidebar_filters(df, RES_SOURCE)
    
    # Calculate statistics
    stats = {}
    stats['total_production_gwh'] = filtered_df['production_hpp_total_mwh'].sum() / 1000
    stats['avg_yearly_production'] = stats['total_production_gwh'] / len(filtered_df.groupby('year'))
    stats['avg_peak'] = filtered_df['peak_mw'].mean()

    # Render KPI metrics
    render_kpi_metrics(stats, hpp_info['kpi_config'])
    
    st.markdown("---")

    # Create monthly aggregation
    monthly_data = filtered_df.groupby(['year', 'month']).agg({
        'production_hpp_total_mwh': 'sum',
        'production_unit_i_mwh': 'sum',
        'production_unit_ii_mwh': 'sum',
        'production_unit_iii_mwh': 'sum',
        'peak_mw': 'mean',
        'hours_operation_unit_i': 'mean',
        'hours_operation_unit_ii': 'mean',
        'hours_operation_unit_iii': 'mean',
        'upstream_water_level_m': 'mean',
        'downstream_water_level_m': 'mean',
        'net_head_m': 'mean',
        'average_flow_m3s': 'mean'
    }).reset_index()
    monthly_data['year_month'] = monthly_data['year'].astype(str) + '-' + monthly_data['month'].astype(str).str.zfill(2)

    # Create tabs
    tab_names = ["Data", "Production", "Units & Operations", "Flow & Water Levels", "Performance Analysis"]
    tabs = st.tabs(tab_names)

    with tabs[0]:
        data_table.render_data_table_tab(filtered_df)

    with tabs[1]:
        production.render_production_tab(filtered_df, monthly_data, RES_SOURCE)

    with tabs[2]:
        units.render_units_tab(filtered_df, monthly_data, RES_SOURCE)

    with tabs[3]:
        makrochori_specific.render_flow_tab(filtered_df, monthly_data)

    with tabs[4]:
        makrochori_specific.render_performance_tab(filtered_df)

    # Render footer
    years = sorted(filtered_df['year'].unique())
    render_hpp_footer(
        plant_name=hpp_info['full_name'],
        plant_type=hpp_info['plant_type'],
        years_range=(years[0] if years else 'N/A', years[-1] if years else 'N/A'),
        total_records=len(filtered_df)
    )
