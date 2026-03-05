"""
Energy & Power Tab - Streamlined version
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def render_energy_power_tab(filtered_df, divide_by=1_000_000, inverter_num=None):
    """Render energy and power analysis."""
    
    st.markdown("### Energy & Power Analysis")
    
    if filtered_df.empty:
        st.info("No data available")
        return
    
    # Energy Analysis
    if 'energy_ac' in filtered_df.columns:
        st.markdown("#### AC Energy Production")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Daily energy
            df_plot = filtered_df.copy()
            df_plot['energy_mwh'] = df_plot['energy_ac'] / divide_by
            
            fig = px.bar(
                df_plot,
                x='date',
                y='energy_mwh',
                title='Daily AC Energy Production',
                labels={'energy_mwh': 'Energy (MWh)', 'date': 'Date'}
            )
            fig.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key='energy_daily_bar')
        
        with col2:
            # Cumulative energy
            df_sorted = df_plot.sort_values('date')
            df_sorted['cumulative_energy'] = df_sorted['energy_mwh'].cumsum()
            
            fig = px.line(
                df_sorted,
                x='date',
                y='cumulative_energy',
                title='Cumulative AC Energy Production',
                labels={'cumulative_energy': 'Cumulative Energy (MWh)', 'date': 'Date'}
            )
            fig.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key='energy_cumulative_line')
    
    # Power Analysis  
    if 'ac_power' in filtered_df.columns:
        st.markdown("#### AC Power")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Power over time
            fig = px.line(
                filtered_df,
                x='date',
                y='ac_power',
                title='AC Power Over Time',
                labels={'ac_power': 'Power (kW)', 'date': 'Date'}
            )
            fig.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key='power_ac_line')
        
        with col2:
            # Power distribution
            fig = px.histogram(
                filtered_df,
                x='ac_power',
                nbins=50,
                title='AC Power Distribution',
                labels={'ac_power': 'Power (kW)'}
            )
            fig.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key='power_ac_histogram')
    
    # AC vs DC Comparison
    if 'energy_ac' in filtered_df.columns and 'energy_dc' in filtered_df.columns:
        st.markdown("#### AC vs DC Comparison")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Energy comparison
            df_plot = filtered_df.copy()
            df_plot['energy_ac_mwh'] = df_plot['energy_ac'] / 1_000_000
            df_plot['energy_dc_mwh'] = df_plot['energy_dc'] / 1_000_000
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_plot['date'],
                y=df_plot['energy_ac_mwh'],
                mode='lines',
                name='AC Energy',
                line=dict(color='blue')
            ))
            fig.add_trace(go.Scatter(
                x=df_plot['date'],
                y=df_plot['energy_dc_mwh'],
                mode='lines',
                name='DC Energy',
                line=dict(color='red')
            ))
            
            fig.update_layout(
                title='AC vs DC Energy Over Time',
                xaxis_title='Date',
                yaxis_title='Energy (MWh)',
                height=350
            )
            st.plotly_chart(fig, use_container_width=True, key='acdc_energy_comparison')
        
        with col2:
            # Conversion efficiency
            df_eff = filtered_df.copy()
            df_eff['conversion_efficiency'] = (df_eff['energy_ac'] / df_eff['energy_dc'] * 100)
            df_eff = df_eff[df_eff['conversion_efficiency'].between(50, 100)]
            
            if not df_eff.empty:
                fig = px.line(
                    df_eff,
                    x='date',
                    y='conversion_efficiency',
                    title='AC/DC Conversion Efficiency',
                    labels={'conversion_efficiency': 'Efficiency (%)', 'date': 'Date'}
                )
                fig.update_layout(height=350, showlegend=False)
                st.plotly_chart(fig, use_container_width=True, key='conversion_efficiency')