"""
Inverters View - Aggregated data from all 24 inverters with comparisons
"""

import streamlit as st
import pandas as pd
from pathlib import Path
from config import PV_PREPROCESSING_CONFIG
from dashboard.utils.data_loader import load_pv_data
from dashboard.utils.filters import apply_sidebar_filters
from dashboard.tabs.pv import energy, technical, comparison, data_table


def render():
    """Render aggregated inverters view with comparisons."""
    # Load all inverter data
    output_dir = Path(PV_PREPROCESSING_CONFIG['output_dir']) / PV_PREPROCESSING_CONFIG['daily_dirname']
    _, _, inverters_dict, _, _, _, _ = load_pv_data(output_dir)
    
    if not inverters_dict:
        st.error("No inverter data available")
        return
    
    # Aggregate all inverters
    all_dfs = []
    for inv_num, inv_df in inverters_dict.items():
        inv_df = inv_df.copy()
        inv_df['inverter_id'] = f"INV{inv_num:02d}"
        all_dfs.append(inv_df)
    
    combined_df = pd.concat(all_dfs, ignore_index=True)
    
    # Apply date filters
    filtered_df = apply_sidebar_filters(combined_df, 'pv_inverters')
    
    # Calculate aggregated metrics (sum energies, average others)
    agg_dict = {}
    
    # Sum energy columns
    energy_cols = [col for col in filtered_df.columns if 'energy' in col.lower() or 'yield' in col.lower()]
    for col in energy_cols:
        if col in filtered_df.columns:
            agg_dict[col] = 'sum'
    
    # Average everything else
    numeric_cols = filtered_df.select_dtypes(include=['number']).columns
    for col in numeric_cols:
        if col not in agg_dict:
            agg_dict[col] = 'mean'
    
    aggregated_df = filtered_df.groupby('date').agg(agg_dict).reset_index()
    
    # Display key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if 'energy_ac' in aggregated_df.columns:
            total_energy = aggregated_df['energy_ac'].sum() / 1_000_000  # Convert to MWh
            st.metric("Total AC Energy", f"{total_energy:.2f} MWh")
    
    with col2:
        if 'ac_power' in aggregated_df.columns:
            avg_power = aggregated_df['ac_power'].mean()
            st.metric("Avg AC Power", f"{avg_power:.2f} kW")
    
    with col3:
        if 'efficiency' in aggregated_df.columns:
            avg_efficiency = aggregated_df['efficiency'].mean()
            st.metric("Avg Efficiency", f"{avg_efficiency:.2f}%")
    
    with col4:
        # Count active inverters per day
        active_inv_df = filtered_df[filtered_df['energy_ac'] > 0].groupby('date')['inverter_id'].nunique().reset_index()
        avg_active = active_inv_df['inverter_id'].mean() if not active_inv_df.empty else 0
        st.metric("Avg Active Inverters", f"{avg_active:.1f} / 24")
    
    # Tabs for different analyses
    tabs = st.tabs([
        "Inverter Comparison",
        "Energy & Power",
        "Technical Metrics", 
        "Data Table"
    ])
    
    with tabs[0]:
        # Pass individual inverter data for comparison
        comparison.render_comparison_tab(filtered_df, inverters_dict)
    
    with tabs[1]:
        energy.render_energy_power_tab(aggregated_df)
    
    with tabs[2]:
        technical.render_technical_tab(aggregated_df, None, None)
    
    with tabs[3]:
        data_table.render_data_table_tab(aggregated_df, "Aggregated Inverters")