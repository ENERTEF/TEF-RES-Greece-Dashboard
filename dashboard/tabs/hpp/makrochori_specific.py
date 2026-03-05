import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from dashboard.utils.calculations import MONTH_NAMES


def render_flow_tab(filtered_df, monthly_data):
    """Render flow and water levels tab."""
    st.subheader("Flow & Water Level Analysis")
    
    # Water levels
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly_data['year_month'],
        y=monthly_data['upstream_water_level_m'],
        name='Upstream Level',
        line=dict(color='#17becf', width=2),
        mode='lines+markers'
    ))
    fig.add_trace(go.Scatter(
        x=monthly_data['year_month'],
        y=monthly_data['downstream_water_level_m'],
        name='Downstream Level',
        line=dict(color='#d62728', width=2),
        mode='lines+markers'
    ))
    fig.update_layout(
        title='Water Levels (Upstream vs Downstream)',
        xaxis_title='Month',
        yaxis_title='Water Level (m)',
        hovermode='x unified',
        xaxis_tickangle=-45
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Net head
    fig = px.line(
        monthly_data,
        x='year_month',
        y='net_head_m',
        title='Net Head',
        labels={'net_head_m': 'Net Head (m)'},
        color_discrete_sequence=['#2ca02c'],
        markers=True
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # Average flow
    fig = px.line(
        monthly_data,
        x='year_month',
        y='average_flow_m3s',
        title='Average Flow Rate',
        labels={'average_flow_m3s': 'Flow Rate (m³/s)'},
        color_discrete_sequence=['#9467bd'],
        markers=True
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # Summary metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_upstream = filtered_df['upstream_water_level_m'].mean()
        avg_downstream = filtered_df['downstream_water_level_m'].mean()
        st.metric("Avg Upstream Level", f"{avg_upstream:.2f} m")
        st.metric("Avg Downstream Level", f"{avg_downstream:.2f} m")
    
    with col2:
        avg_net_head = filtered_df['net_head_m'].mean()
        max_net_head = filtered_df['net_head_m'].max()
        st.metric("Avg Net Head", f"{avg_net_head:.2f} m")
        st.metric("Max Net Head", f"{max_net_head:.2f} m")
    
    with col3:
        avg_flow = filtered_df['average_flow_m3s'].mean()
        max_flow = filtered_df['max_flow_m3s'].max()
        st.metric("Avg Flow Rate", f"{avg_flow:.2f} m³/s")
        st.metric("Max Flow Rate", f"{max_flow:.2f} m³/s")


def render_performance_tab(filtered_df):
    """Render performance analysis tab."""
    st.subheader("Performance Analysis")
    
    # Production vs flow correlation
    fig = px.scatter(
        filtered_df.sample(min(1000, len(filtered_df))),
        x='average_flow_m3s',
        y='production_hpp_total_mwh',
        title='Production vs Flow Rate',
        labels={'average_flow_m3s': 'Flow Rate (m³/s)', 'production_hpp_total_mwh': 'Production (MWh)'},
        color='net_head_m',
        color_continuous_scale='Viridis',
        opacity=0.6
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Production vs net head
    fig = px.scatter(
        filtered_df.sample(min(1000, len(filtered_df))),
        x='net_head_m',
        y='production_hpp_total_mwh',
        title='Production vs Net Head',
        labels={'net_head_m': 'Net Head (m)', 'production_hpp_total_mwh': 'Production (MWh)'},
        color='average_flow_m3s',
        color_continuous_scale='Blues',
        opacity=0.6
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Capacity factor if available
    if 'capacity_factor' in filtered_df.columns:
        avg_by_month = filtered_df.groupby('month')['capacity_factor'].mean().reset_index()
        avg_by_month['month_name'] = avg_by_month['month'].map(lambda x: MONTH_NAMES[x-1])
        
        fig = px.bar(
            avg_by_month,
            x='month_name',
            y='capacity_factor',
            title='Average Capacity Factor by Month',
            labels={'capacity_factor': 'Capacity Factor (%)'},
            color='capacity_factor',
            color_continuous_scale='RdYlGn'
        )
        st.plotly_chart(fig, use_container_width=True)
