"""
Sensors View - Weather and environmental data
"""

import streamlit as st
import plotly.express as px
from pathlib import Path
from config import PV_PREPROCESSING_CONFIG
from dashboard.utils.data_loader import load_pv_data
from dashboard.utils.filters import apply_sidebar_filters
from dashboard.tabs.pv import data_table


def render():
    """Render sensors (weather) view."""
    # Load sensor data
    output_dir = Path(PV_PREPROCESSING_CONFIG['output_dir']) / PV_PREPROCESSING_CONFIG['daily_dirname']
    _, sensors_df, _, _, _, _, _ = load_pv_data(output_dir)
    
    if sensors_df is None or sensors_df.empty:
        st.error("No sensor data available")
        return
    
    # Apply filters
    filtered_df = apply_sidebar_filters(sensors_df, 'pv_sensors')
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if 'irradiance' in filtered_df.columns:
            avg_irrad = filtered_df['irradiance'].mean()
            st.metric("Avg Irradiance", f"{avg_irrad:.2f} W/m²")
    
    with col2:
        if 'temperature' in filtered_df.columns:
            avg_temp = filtered_df['temperature'].mean()
            st.metric("Avg Temperature", f"{avg_temp:.2f} °C")
    
    with col3:
        if 'windspeed' in filtered_df.columns:
            avg_wind = filtered_df['windspeed'].mean()
            st.metric("Avg Wind Speed", f"{avg_wind:.2f} m/s")
    
    with col4:
        if 'humidity' in filtered_df.columns:
            avg_hum = filtered_df['humidity'].mean()
            st.metric("Avg Humidity", f"{avg_hum/10:.2f}%")
    
    # Tabs
    tabs = st.tabs(["Environmental Analysis", "Data Table"])
    
    with tabs[0]:
        _render_environmental_analysis(filtered_df)
    
    with tabs[1]:
        data_table.render_data_table_tab(filtered_df, "Sensors")


def _render_environmental_analysis(df):
    """Render environmental analysis."""
    
    st.markdown("### Environmental Conditions")
    
    # Irradiance
    if 'irradiance' in df.columns:
        st.markdown("#### Solar Irradiance")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.line(
                df,
                x='date',
                y='irradiance',
                title='Daily Avg Irradiance',
                labels={'irradiance': 'Irradiance (W/m²)', 'date': 'Date'}
            )
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True, key='irrad_line')
        
        with col2:
            fig = px.histogram(
                df,
                x='irradiance',
                nbins=50,
                title='Irradiance Distribution',
                labels={'irradiance': 'Irradiance (W/m²)'}
            )
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True, key='irrad_hist')
    
    # Temperature
    if 'temperature' in df.columns:
        st.markdown("#### Temperature")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.line(
                df,
                x='date',
                y='temperature',
                title='Daily Avg Temperature',
                labels={'temperature': 'Temperature (°C)', 'date': 'Date'}
            )
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True, key='temp_line')
        
        with col2:
            fig = px.histogram(
                df,
                x='temperature',
                nbins=50,
                title='Temperature Distribution',
                labels={'temperature': 'Temperature (°C)'}
            )
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True, key='temp_hist')
    
    # Wind
    if 'windspeed' in df.columns:
        st.markdown("#### Wind Conditions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.line(
                df,
                x='date',
                y='windspeed',
                title='Daily Avg Wind Speed',
                labels={'windspeed': 'Wind Speed (m/s)', 'date': 'Date'}
            )
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True, key='wind_line')
        
        with col2:
            fig = px.histogram(
                df,
                x='windspeed',
                nbins=50,
                title='Wind Speed Distribution',
                labels={'windspeed': 'Wind Speed (m/s)'}
            )
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True, key='wind_hist')