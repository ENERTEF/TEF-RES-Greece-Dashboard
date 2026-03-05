import streamlit as st
import pandas as pd
from dashboard.utils.data_loader import load_wind_data
from dashboard.utils.filters import apply_wind_sidebar_filters
from config import WIND_PREPROCESSING_CONFIG

def render(turbine_id):
    """Render individual turbine view with tabs."""
    
    # Load data
    scada_df, alarm_df, daily_df, turbine_summary = load_wind_data(WIND_PREPROCESSING_CONFIG['output_dir'])
    
    if scada_df is None or scada_df.empty:
        st.error("No SCADA data available")
        return
    
    # Filter for selected turbine
    turbine_df = scada_df[scada_df['turbine_id'] == turbine_id].copy()
    
    if turbine_df.empty:
        st.warning(f"No data available for turbine {turbine_id}")
        return
    
    # Apply sidebar filters
    filtered_df = apply_wind_sidebar_filters(turbine_df, turbine_id)
    
    # Filter alarms for this turbine
    filtered_alarms = None
    if alarm_df is not None:
        filtered_alarms = alarm_df[alarm_df['turbine_id'] == turbine_id].copy()
        if 'timestamp_start' in filtered_alarms.columns:
            # Filter alarms by date range
            if 'date' in filtered_df.columns:
                min_date = pd.to_datetime(filtered_df['date'].min())
                max_date = pd.to_datetime(filtered_df['date'].max())
                filtered_alarms = filtered_alarms[
                    (filtered_alarms['timestamp_start'] >= min_date) &
                    (filtered_alarms['timestamp_start'] <= max_date)
                ]
    
    # Header with turbine info
    st.markdown(f"## Turbine {turbine_id}")
    
    # Key metrics row
    _render_key_metrics(filtered_df, filtered_alarms)
    
    st.markdown("---")
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs([
        "Data Table",
        "Metrics Analysis", 
        "Alarms & Events"
    ])
    
    with tab1:
        from dashboard.tabs.wind import data_table
        data_table.render_data_table_tab(filtered_df, turbine_id)
    
    with tab2:
        from dashboard.tabs.wind import metrics
        metrics.render_metrics_tab(filtered_df, turbine_id)
    
    with tab3:
        from dashboard.tabs.wind import alarms
        alarms.render_alarms_tab(filtered_alarms, turbine_id)


def _render_key_metrics(df, alarm_df):
    """Render key performance metrics."""
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        if 'energy_kwh' in df.columns:
            total_energy = df['energy_kwh'].sum() / 1000000  # Convert to GWh
            st.metric("Total Energy", f"{total_energy:.3f} GWh")
        else:
            st.metric("Total Energy", "N/A")
    
    with col2:
        if 'power_kw' in df.columns:
            avg_power = df['power_kw'].mean()
            st.metric("Avg Power", f"{avg_power:.1f} kW")
        else:
            st.metric("Avg Power", "N/A")
    
    with col3:
        if 'power_kw' in df.columns:
            RATED_CAPACITY = 3000  # kW
            capacity_factor = (df['power_kw'].mean() / RATED_CAPACITY) * 100
            st.metric("Capacity Factor", f"{capacity_factor:.1f}%")
        else:
            st.metric("Capacity Factor", "N/A")
    
    with col4:
        if 'power_kw' in df.columns:
            availability = (df['power_kw'] > 0).mean() * 100
            st.metric("Availability", f"{availability:.1f}%")
        else:
            st.metric("Availability", "N/A")
    
    with col5:
        if alarm_df is not None and len(alarm_df) > 0:
            alarm_count = len(alarm_df)
            st.metric("Alarms", f"{alarm_count}")
        else:
            st.metric("Alarms", "0")