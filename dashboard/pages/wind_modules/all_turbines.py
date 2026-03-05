import streamlit as st
import pandas as pd
from dashboard.utils.data_loader import load_wind_data
from dashboard.utils.filters import apply_wind_sidebar_filters
from config import WIND_PREPROCESSING_CONFIG

def render():
    """Render all turbines view with tabs."""
    
    # Load data
    scada_df, alarm_df, daily_df, turbine_summary = load_wind_data(WIND_PREPROCESSING_CONFIG['output_dir'])
    
    if scada_df is None or scada_df.empty:
        st.error("No SCADA data available")
        return
    
    # Apply sidebar filters (no turbine filter for "all")
    filtered_df = apply_wind_sidebar_filters(scada_df, turbine_id=None)
    
    # Filter alarms by date range
    filtered_alarms = None
    if alarm_df is not None:
        if 'timestamp_start' in alarm_df.columns and 'date' in filtered_df.columns:
            min_date = pd.to_datetime(filtered_df['date'].min())
            max_date = pd.to_datetime(filtered_df['date'].max())
            filtered_alarms = alarm_df[
                (alarm_df['timestamp_start'] >= min_date) &
                (alarm_df['timestamp_start'] <= max_date)
            ]
        else:
            filtered_alarms = alarm_df.copy()
    
    # Header
    st.markdown("## Wind Farm - All Turbines")
    
    # Farm-level key metrics
    _render_farm_metrics(filtered_df, filtered_alarms)
    
    st.markdown("---")
    
    # Create tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "Data",
        "Metrics Analysis",
        "Turbine Comparison",
        "Alarms & Events"
    ])
    
    with tab1:
        from dashboard.tabs.wind import data_table
        data_table.render_data_table_tab(filtered_df)
    
    with tab2:
        from dashboard.tabs.wind import metrics
        metrics.render_metrics_tab(filtered_df)
    
    with tab3:
        from dashboard.tabs.wind import comparison
        comparison.render_comparison_tab(filtered_df, filtered_alarms)
    
    with tab4:
        from dashboard.tabs.wind import alarms
        alarms.render_alarms_tab(filtered_alarms)


def _render_farm_metrics(df, alarm_df):
    """Render farm-level key metrics."""
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        if 'energy_kwh' in df.columns:
            total_energy = df['energy_kwh'].sum() / 1000000  # Convert to GWh
            st.metric("Farm Total Energy", f"{total_energy:.3f} GWh")
        else:
            st.metric("Farm Total Energy", "N/A")
    
    with col2:
        if 'power_kw' in df.columns:
            # Average across all turbines at each timestamp
            avg_farm_power = df.groupby('timestamp')['power_kw'].sum().mean()
            st.metric("Avg Farm Power", f"{avg_farm_power:.1f} kW")
        else:
            st.metric("Avg Farm Power", "N/A")
    
    with col3:
        if 'power_kw' in df.columns:
            RATED_CAPACITY_TOTAL = 8000  # 4 turbines × 2000 kW
            avg_power_total = df.groupby('timestamp')['power_kw'].sum().mean()
            capacity_factor = (avg_power_total / RATED_CAPACITY_TOTAL) * 100
            st.metric("Farm Capacity Factor", f"{capacity_factor:.1f}%")
        else:
            st.metric("Farm Capacity Factor", "N/A")
    
    with col4:
        if 'turbine_id' in df.columns:
            turbine_count = df['turbine_id'].nunique()
            st.metric("Active Turbines", f"{turbine_count}/4")
        else:
            st.metric("Active Turbines", "N/A")
    
    with col5:
        if alarm_df is not None and len(alarm_df) > 0:
            alarm_count = len(alarm_df)
            st.metric("Total Alarms", f"{alarm_count}")
        else:
            st.metric("Total Alarms", "0")