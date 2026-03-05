"""
Strings View - DC string-level data with aggregation and top-5 comparisons
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from config import PV_PREPROCESSING_CONFIG
from dashboard.utils.data_loader import load_pv_data
from dashboard.utils.filters import apply_sidebar_filters
from dashboard.tabs.pv import data_table


def render():
    """Render strings (DC detail) view."""
    # Load string data
    output_dir = Path(PV_PREPROCESSING_CONFIG['output_dir']) / PV_PREPROCESSING_CONFIG['daily_dirname']
    _, _, _, strings_current_df, strings_energy_df, strings_power_df, _ = load_pv_data(output_dir)
    
    # Tabs for different string data types
    tabs = st.tabs(["DC Current", "DC Energy", "DC Power"])
    
    with tabs[0]:
        if strings_current_df is not None and not strings_current_df.empty:
            _render_string_data(strings_current_df, "DC Current", "A")
        else:
            st.info("No DC current data available")
    
    with tabs[1]:
        if strings_energy_df is not None and not strings_energy_df.empty:
            _render_string_data(strings_energy_df, "DC Energy", "kWh")
        else:
            st.info("No DC energy data available")
    
    with tabs[2]:
        if strings_power_df is not None and not strings_power_df.empty:
            _render_string_data(strings_power_df, "DC Power", "kW")
        else:
            st.info("No DC power data available")


def _render_string_data(df, data_type, unit):
    """Render analysis for a specific string data type."""
    
    # Apply filters
    filtered_df = apply_sidebar_filters(df, f'pv_strings_{data_type.lower().replace(" ", "_")}')
    
    # Get string columns (exclude date and metadata)
    string_cols = [col for col in filtered_df.columns 
                   if col not in ['date', 'Date Time'] and 'str_' in col.lower()]
    
    if not string_cols:
        st.info(f"No {data_type} string columns found")
        return
    
    # Calculate aggregated metrics
    st.markdown(f"### Aggregated {data_type}")
    
    # Sum/average across all strings per day
    filtered_df['total'] = filtered_df[string_cols].sum(axis=1)
    filtered_df['average'] = filtered_df[string_cols].mean(axis=1)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(f"Total Avg {data_type}", f"{filtered_df['total'].mean():.2f} {unit}")
    
    with col2:
        st.metric(f"String Avg {data_type}", f"{filtered_df['average'].mean():.2f} {unit}")
    
    with col3:
        st.metric("Total Strings", len(string_cols))
    
    with col4:
        st.metric("Data Records", len(filtered_df))
    
    # Aggregated plots
    st.markdown("#### Aggregated Trends")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.line(
            filtered_df,
            x='date',
            y='total',
            title=f'Total {data_type} (All Strings)',
            labels={'total': f'{data_type} ({unit})', 'date': 'Date'}
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True, key=f'{data_type}_total_line')
    
    with col2:
        fig = px.line(
            filtered_df,
            x='date',
            y='average',
            title=f'Average {data_type} per String',
            labels={'average': f'{data_type} ({unit})', 'date': 'Date'}
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True, key=f'{data_type}_avg_line')
    
    # String comparison - pie chart and top-5
    st.markdown("#### String Comparison")
    
    # Calculate total per string
    string_totals = filtered_df[string_cols].sum().reset_index()
    string_totals.columns = ['string', 'total']
    string_totals = string_totals.sort_values('total', ascending=False)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Pie chart - show top 100, group rest as "Others"
        top_n = 50
        if len(string_totals) > top_n:
            top_strings = string_totals.head(top_n)
            others_total = string_totals.iloc[top_n:]['total'].sum()
            
            if others_total > 0:
                others_row = pd.DataFrame({'string': ['Others'], 'total': [others_total]})
                pie_data = pd.concat([top_strings, others_row], ignore_index=True)
            else:
                pie_data = top_strings
        else:
            pie_data = string_totals
        
        fig = px.pie(
            pie_data,
            values='total',
            names='string',
            title=f'{data_type} Distribution by String (%) - Top {top_n} and Others',
            hole=0.3
        )
        fig.update_traces(textposition='inside', textinfo='percent')
        fig.update_layout(height=500, showlegend=True)
        st.plotly_chart(fig, use_container_width=True, key=f'{data_type}_pie')
    
    with col2:
        # Bar chart - top 10
        top_10 = string_totals.head(10)
        
        fig = px.bar(
            top_10,
            x='string',
            y='total',
            title=f'Top 10 Strings by Total {data_type}',
            labels={'total': f'Total {data_type} ({unit})', 'string': 'String'}
        )
        fig.update_layout(height=500)
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True, key=f'{data_type}_top10_bar')
    
    # Top 5 strings over time
    st.markdown("#### Top 5 Strings - Trend Over Time")
    
    top_5_strings = string_totals.head(5)['string'].tolist()
    
    # Prepare data for line plot
    top_5_df = filtered_df[['date'] + top_5_strings].copy()
    top_5_melted = top_5_df.melt(id_vars=['date'], var_name='string', value_name='value')
    
    fig = px.line(
        top_5_melted,
        x='date',
        y='value',
        color='string',
        title=f'Top 5 Strings - {data_type} Over Time',
        labels={'value': f'{data_type} ({unit})', 'date': 'Date', 'string': 'String'}
    )
    fig.update_layout(height=400, hovermode='x unified')
    st.plotly_chart(fig, use_container_width=True, key=f'{data_type}_top5_line')
    
    # Data table tab
    st.markdown("### Data Table")
    data_table.render_data_table_tab(filtered_df, f"Strings - {data_type}")