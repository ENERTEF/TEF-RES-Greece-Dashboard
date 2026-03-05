"""
Site View - Site-level aggregated data
"""

import streamlit as st
from pathlib import Path
from config import PV_PREPROCESSING_CONFIG
from dashboard.utils.data_loader import load_pv_data
from dashboard.utils.filters import apply_sidebar_filters
from dashboard.tabs.pv import energy, technical, data_table


def render():
    """Render site-level view."""
    # Load site data
    output_dir = Path(PV_PREPROCESSING_CONFIG['output_dir']) / PV_PREPROCESSING_CONFIG['daily_dirname']
    site_df, _, _, _, _, _, _ = load_pv_data(output_dir)
    
    if site_df is None or site_df.empty:
        st.error("No site data available")
        return
    
    # Apply filters
    filtered_df = apply_sidebar_filters(site_df, 'pv_site')
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if 'energy_ac' in filtered_df.columns:
            total_energy = filtered_df['energy_ac'].sum() / 1_000
            st.metric("Total AC Energy", f"{total_energy:.2f} MWh")
    
    with col2:
        if 'energy_dc' in filtered_df.columns:
            total_energy_dc = filtered_df['energy_dc'].sum() / 1_000
            st.metric("Total DC Energy", f"{total_energy_dc:.2f} MWh")
    
    with col3:
        if 'efficiency' in filtered_df.columns:
            avg_eff = filtered_df['efficiency'].mean()
            st.metric("Avg Efficiency", f"{avg_eff*100:.2f}%")
    
    with col4:
        st.metric("Data Records", len(filtered_df))
    
    # Tabs
    tabs = st.tabs([
        "Energy & Power",
        "Technical Metrics",
        "Data Table"
    ])
    
    with tabs[0]:
        energy.render_energy_power_tab(filtered_df, divide_by=1_000)
    
    with tabs[1]:
        technical.render_technical_tab(filtered_df, None, None)
    
    with tabs[2]:
        data_table.render_data_table_tab(filtered_df, "Site")