"""
Technical Metrics Tab - Streamlined version
"""

import streamlit as st
import pandas as pd
import plotly.express as px


def render_technical_tab(filtered_df, inverter_num=None, sensors_df=None):
    """Render technical metrics analysis."""
    
    st.markdown("### Technical Metrics")
    
    if filtered_df.empty:
        st.info("No data available")
        return
    
    # Power Factor
    if 'power_factor' in filtered_df.columns:
        st.markdown("#### Power Factor")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.line(
                filtered_df,
                x='date',
                y='power_factor',
                title='Power Factor Over Time',
                labels={'power_factor': 'Power Factor', 'date': 'Date'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key='pf_line')
        
        with col2:
            fig = px.histogram(
                filtered_df,
                x='power_factor',
                nbins=50,
                title='Power Factor Distribution',
                labels={'power_factor': 'Power Factor'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key='pf_hist')
    
    # Inverter Frequency
    if 'frequency' in filtered_df.columns:
        st.markdown("#### Inverter Frequency")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.line(
                filtered_df,
                x='date',
                y='frequency',
                title='Inverter Frequency Over Time',
                labels={'frequency': 'Frequency (Hz)', 'date': 'Date'}
            )
            # Add 50Hz reference line
            fig.add_hline(y=50, line_dash="dash", line_color="red", annotation_text="50Hz")
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key='freq_line')
        
        with col2:
            fig = px.histogram(
                filtered_df,
                x='frequency',
                nbins=50,
                title='Frequency Distribution',
                labels={'frequency': 'Frequency (Hz)'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key='freq_hist')
    
    # Efficiency
    if 'efficiency' in filtered_df.columns:
        st.markdown("#### Efficiency")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.line(
                filtered_df,
                x='date',
                y='efficiency',
                title='Efficiency Over Time',
                labels={'efficiency': 'Efficiency (%)', 'date': 'Date'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key='eff_line')
        
        with col2:
            fig = px.histogram(
                filtered_df,
                x='efficiency',
                nbins=50,
                title='Efficiency Distribution',
                labels={'efficiency': 'Efficiency (%)'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key='eff_hist')
    
    # Yield Analysis
    yield_cols = [col for col in filtered_df.columns if 'yield' in col.lower()]
    
    if yield_cols:
        with st.expander("Yield Analysis", expanded=False):
        
            for i in range(0, len(yield_cols), 2):
                col1, col2 = st.columns(2)
                
                with col1:
                    if i < len(yield_cols):
                        col_name = yield_cols[i]
                        safe_key = col_name.replace('.', '_').replace(' ', '_').replace('-', '_').lower()
                        
                        fig = px.line(
                            filtered_df,
                            x='date',
                            y=col_name,
                            title=col_name.replace('_', ' ').title(),
                            labels={col_name: 'Yield', 'date': 'Date'}
                        )
                        fig.update_layout(height=300, showlegend=False)
                        st.plotly_chart(fig, use_container_width=True, key=f'yield_{safe_key}')
                
                with col2:
                    if i + 1 < len(yield_cols):
                        col_name = yield_cols[i + 1]
                        safe_key = col_name.replace('.', '_').replace(' ', '_').replace('-', '_').lower()
                        
                        fig = px.line(
                            filtered_df,
                            x='date',
                            y=col_name,
                            title=col_name.replace('_', ' ').title(),
                            labels={col_name: 'Yield', 'date': 'Date'}
                        )
                        fig.update_layout(height=300, showlegend=False)
                        st.plotly_chart(fig, use_container_width=True, key=f'yield_{safe_key}')    
    
    # Performance Ratios
    pr_columns = [col for col in filtered_df.columns if 'performance_ratio' in col.lower()]
    
    if pr_columns:
        with st.expander("Performance Ratios", expanded=False):        
            for i in range(0, len(pr_columns), 2):
                col_left, col_right = st.columns(2)
                
                with col_left:
                    if i < len(pr_columns):
                        col_name = pr_columns[i]
                        # Convert to percentage if values are between 0 and 1
                        df_plot = filtered_df.copy()
                        if df_plot[col_name].max() <= 1:
                            df_plot[col_name] = df_plot[col_name] * 100
                        
                        safe_key = col_name.replace('.', '_').replace(' ', '_').replace('-', '_').lower()
                        
                        fig = px.line(
                            df_plot,
                            x='date',
                            y=col_name,
                            title=col_name.replace('_', ' ').title(),
                            labels={col_name: 'PR (%)', 'date': 'Date'}
                        )
                        fig.update_layout(height=300, showlegend=False)
                        st.plotly_chart(fig, use_container_width=True, key=f'pr_{safe_key}')
                
                with col_right:
                    if i + 1 < len(pr_columns):
                        col_name = pr_columns[i + 1]
                        df_plot = filtered_df.copy()
                        if df_plot[col_name].max() <= 1:
                            df_plot[col_name] = df_plot[col_name] * 100
                        
                        safe_key = col_name.replace('.', '_').replace(' ', '_').replace('-', '_').lower()
                        
                        fig = px.line(
                            df_plot,
                            x='date',
                            y=col_name,
                            title=col_name.replace('_', ' ').title(),
                            labels={col_name: 'PR (%)', 'date': 'Date'}
                        )
                        fig.update_layout(height=300, showlegend=False)
                        st.plotly_chart(fig, use_container_width=True, key=f'pr_{safe_key}')