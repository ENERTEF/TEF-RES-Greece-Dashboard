"""
Soiling View - Soiling sensor data
"""

import streamlit as st
import plotly.express as px
from pathlib import Path
from config import PV_PREPROCESSING_CONFIG
from dashboard.utils.data_loader import load_pv_data
from dashboard.utils.filters import apply_sidebar_filters
from dashboard.tabs.pv import data_table


def render():
    """Render soiling data view."""
    # Load soiling data
    output_dir = Path(PV_PREPROCESSING_CONFIG['output_dir']) / PV_PREPROCESSING_CONFIG['daily_dirname']
    _, _, _, _, _, _, soiling_df = load_pv_data(output_dir)
    
    if soiling_df is None or soiling_df.empty:
        st.error("No soiling data available")
        return
    
    # Apply filters
    filtered_df = apply_sidebar_filters(soiling_df, 'pv_soiling')
    
    # Find soiling loss columns
    soiling_cols = [col for col in filtered_df.columns if 'tr_loss' in col.lower() or 'soiling' in col.lower()]
    
    if soiling_cols:
        # Key metrics
        cols = st.columns(len(soiling_cols))
        for i, col_name in enumerate(soiling_cols):
            with cols[i]:
                avg_loss = filtered_df[col_name].mean()
                st.metric(col_name.replace('_', ' ').title(), f"{avg_loss:.2f}%")
    
    # Tabs
    tabs = st.tabs(["Soiling Analysis", "Data Table"])
    
    with tabs[0]:
        _render_soiling_analysis(filtered_df, soiling_cols)
    
    with tabs[1]:
        data_table.render_data_table_tab(filtered_df, "Soiling")


def _render_soiling_analysis(df, soiling_cols):
    """Render soiling analysis."""
    
    st.markdown("### Soiling Loss Analysis")
    
    if not soiling_cols:
        st.info("No soiling loss columns found")
        return
    
    # Plot each sensor
    for col_name in soiling_cols:
        st.markdown(f"#### {col_name.replace('_', ' ').title()}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.line(
                df,
                x='date',
                y=col_name,
                title=f'{col_name} Over Time',
                labels={col_name: 'Loss (%)', 'date': 'Date'}
            )
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True, key=f'{col_name}_line')
        
        with col2:
            fig = px.histogram(
                df,
                x=col_name,
                nbins=30,
                title=f'{col_name} Distribution',
                labels={col_name: 'Loss (%)'}
            )
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True, key=f'{col_name}_hist')