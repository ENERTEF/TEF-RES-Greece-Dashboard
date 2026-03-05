"""
Comparison Tab - Compare inverters with pie charts and top-5 line plots
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px


def render_comparison_tab(filtered_df, inverters_dict):
    """Render inverter comparison with pie charts and top-5 plots."""
    
    st.markdown("### Inverter Comparison")
    
    if 'inverter_id' not in filtered_df.columns:
        st.info("Inverter ID information not available")
        return
    
    # Calculate totals per inverter
    inv_totals = filtered_df.groupby('inverter_id').agg({
        'energy_ac': 'sum' if 'energy_ac' in filtered_df.columns else 'count',
        'efficiency': 'mean' if 'efficiency' in filtered_df.columns else 'count',
        'ac_power': 'mean' if 'ac_power' in filtered_df.columns else 'count'
    }).reset_index()
    
    # Energy Distribution Pie Chart
    st.markdown("#### Energy Distribution by Inverter")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if 'energy_ac' in inv_totals.columns:
            # Convert to MWh
            inv_totals['energy_mwh'] = inv_totals['energy_ac'] / 1_000_000
            
            fig = px.pie(
                inv_totals,
                values='energy_mwh',
                names='inverter_id',
                title='Total AC Energy Distribution (%)',
                hole=0.3
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            fig.update_layout(height=500, showlegend=True)
            st.plotly_chart(fig, use_container_width=True, key='energy_pie')
    
    with col2:
        # Efficiency distribution
        if 'efficiency' in inv_totals.columns:
            fig = px.pie(
                inv_totals,
                values='efficiency',
                names='inverter_id',
                title='Average Efficiency Distribution (%)',
                hole=0.3
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            fig.update_layout(height=500, showlegend=True)
            st.plotly_chart(fig, use_container_width=True, key='efficiency_pie')
    
    # Top 5 Inverters Comparison
    st.markdown("#### Top 5 Inverters - Energy Production Over Time")
    
    if 'energy_ac' in inv_totals.columns:
        # Get top 5 by total energy
        top_5 = inv_totals.nlargest(5, 'energy_ac')['inverter_id'].tolist()
        
        # Filter data for top 5
        top_5_df = filtered_df[filtered_df['inverter_id'].isin(top_5)].copy()
        
        if not top_5_df.empty and 'energy_ac' in top_5_df.columns:
            # Aggregate by date and inverter
            daily_energy = top_5_df.groupby(['date', 'inverter_id'])['energy_ac'].sum().reset_index()
            daily_energy['energy_mwh'] = daily_energy['energy_ac'] / 1_000_000
            
            fig = px.line(
                daily_energy,
                x='date',
                y='energy_mwh',
                color='inverter_id',
                title='Daily Energy Production - Top 5 Inverters',
                labels={'energy_mwh': 'Energy (MWh)', 'date': 'Date', 'inverter_id': 'Inverter'}
            )
            fig.update_layout(height=400, hovermode='x unified')
            st.plotly_chart(fig, use_container_width=True, key='top5_energy_line')
    
    # Top 5 Efficiency Comparison
    st.markdown("#### Top 5 Inverters - Efficiency Over Time")
    
    if 'efficiency' in inv_totals.columns:
        # Get top 5 by average efficiency
        top_5_eff = inv_totals.nlargest(5, 'efficiency')['inverter_id'].tolist()
        
        # Filter data for top 5
        top_5_eff_df = filtered_df[filtered_df['inverter_id'].isin(top_5_eff)].copy()
        
        if not top_5_eff_df.empty and 'efficiency' in top_5_eff_df.columns:
            # Aggregate by date and inverter
            daily_eff = top_5_eff_df.groupby(['date', 'inverter_id'])['efficiency'].mean().reset_index()
            
            fig = px.line(
                daily_eff,
                x='date',
                y='efficiency',
                color='inverter_id',
                title='Daily Average Efficiency - Top 5 Inverters',
                labels={'efficiency': 'Efficiency (%)', 'date': 'Date', 'inverter_id': 'Inverter'}
            )
            fig.update_layout(height=400, hovermode='x unified')
            st.plotly_chart(fig, use_container_width=True, key='top5_eff_line')
    
    # Summary Table
    st.markdown("#### Inverter Performance Summary")
    
    if not inv_totals.empty:
        # Format the summary table
        summary = inv_totals.copy()
        
        if 'energy_mwh' in summary.columns:
            summary['Total Energy (MWh)'] = summary['energy_mwh'].round(2)
            summary = summary.drop('energy_mwh', axis=1)
        
        if 'energy_ac' in summary.columns:
            summary = summary.drop('energy_ac', axis=1)
        
        if 'efficiency' in summary.columns:
            summary['Avg Efficiency (%)'] = summary['efficiency'].round(2)
            summary = summary.drop('efficiency', axis=1)
        
        if 'ac_power' in summary.columns:
            summary['Avg Power (kW)'] = summary['ac_power'].round(2)
            summary = summary.drop('ac_power', axis=1)
        
        # Rename inverter_id
        summary = summary.rename(columns={'inverter_id': 'Inverter'})
        
        # Sort by total energy descending
        if 'Total Energy (MWh)' in summary.columns:
            summary = summary.sort_values('Total Energy (MWh)', ascending=False)
        
        st.dataframe(summary, use_container_width=True, hide_index=True)