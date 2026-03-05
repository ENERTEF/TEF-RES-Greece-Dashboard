import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from dashboard.utils.calculations import MONTH_NAMES


def render_reservoir_tab(filtered_df, monthly_data):
    """Render reservoir level analysis tab."""
    st.subheader("Reservoir Level Analysis")
    
    # Monthly time series
    fig = px.line(
        monthly_data,
        x='year_month',
        y='reservoir_water_level_m',
        title='Monthly Average Reservoir Water Level',
        labels={'year_month': 'Month', 'reservoir_water_level_m': 'Water Level (m)'},
        color_discrete_sequence=['#17becf'],
        markers=True
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # Average by month and year
    col1, col2 = st.columns(2)
    
    with col1:
        avg_by_month = filtered_df.groupby('month')['reservoir_water_level_m'].mean().reset_index()
        avg_by_month['month_name'] = avg_by_month['month'].map(lambda x: MONTH_NAMES[x-1])
        
        fig = px.bar(
            avg_by_month,
            x='month_name',
            y='reservoir_water_level_m',
            title='Average Water Level by Month (Seasonal Pattern)',
            labels={'month_name': 'Month', 'reservoir_water_level_m': 'Avg Water Level (m)'},
            color='reservoir_water_level_m',
            color_continuous_scale='Blues'
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        avg_by_year = filtered_df.groupby('year')['reservoir_water_level_m'].mean().reset_index()
        
        fig = px.bar(
            avg_by_year,
            x='year',
            y='reservoir_water_level_m',
            title='Average Water Level by Year',
            labels={'year': 'Year', 'reservoir_water_level_m': 'Avg Water Level (m)'},
            color='reservoir_water_level_m',
            color_continuous_scale='Viridis'
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    # Distribution
    fig = px.histogram(
        filtered_df,
        x='reservoir_water_level_m',
        nbins=40,
        title='Reservoir Level Distribution',
        labels={'reservoir_water_level_m': 'Water Level (m)'},
        color_discrete_sequence=['#2ca02c']
    )
    fig.update_layout(yaxis_title='Number of Days')
    st.plotly_chart(fig, use_container_width=True)
    
    # Summary statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Average Level", f"{filtered_df['reservoir_water_level_m'].mean():.2f} m")
    with col2:
        st.metric("Maximum Level", f"{filtered_df['reservoir_water_level_m'].max():.2f} m")
    with col3:
        st.metric("Minimum Level", f"{filtered_df['reservoir_water_level_m'].min():.2f} m")
    with col4:
        std_dev = filtered_df['reservoir_water_level_m'].std()
        st.metric("Std Deviation", f"{std_dev:.2f} m")


def render_inflow_tab(filtered_df, monthly_data):
    """Render natural inflow analysis tab."""
    st.subheader("Natural Inflow Analysis")
    
    # Monthly inflow
    monthly_data['daily_natural_inflow_million_m3'] = monthly_data['daily_natural_inflow_m3'] / 1e6
    
    fig = px.bar(
        monthly_data,
        x='year_month',
        y='daily_natural_inflow_million_m3',
        title='Monthly Total Natural Inflow',
        labels={'year_month': 'Month', 'daily_natural_inflow_million_m3': 'Inflow (Million m³)'},
        color='daily_natural_inflow_million_m3',
        color_continuous_scale='Blues'
    )
    fig.update_layout(xaxis_tickangle=-45, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    
    # Average flow rate
    fig = px.line(
        monthly_data,
        x='year_month',
        y='avg_natural_inflow_m3s',
        title='Monthly Average Flow Rate',
        labels={'year_month': 'Month', 'avg_natural_inflow_m3s': 'Flow Rate (m³/s)'},
        color_discrete_sequence=['#2ca02c'],
        markers=True
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # Seasonal patterns
    col1, col2 = st.columns(2)
    
    with col1:
        avg_by_month = filtered_df.groupby('month')['avg_natural_inflow_m3s'].mean().reset_index()
        avg_by_month['month_name'] = avg_by_month['month'].map(lambda x: MONTH_NAMES[x-1])
        
        fig = px.bar(
            avg_by_month,
            x='month_name',
            y='avg_natural_inflow_m3s',
            title='Average Inflow by Month (Seasonal)',
            labels={'month_name': 'Month', 'avg_natural_inflow_m3s': 'Avg Flow (m³/s)'},
            color='avg_natural_inflow_m3s',
            color_continuous_scale='Greens'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Inflow vs reservoir level correlation
        fig = px.scatter(
            filtered_df.sample(min(500, len(filtered_df))),
            x='avg_natural_inflow_m3s',
            y='reservoir_water_level_m',
            title='Inflow vs Reservoir Level',
            labels={'avg_natural_inflow_m3s': 'Inflow (m³/s)', 'reservoir_water_level_m': 'Water Level (m)'},
            color='month',
            color_continuous_scale='Viridis',
            opacity=0.6
        )
        st.plotly_chart(fig, use_container_width=True)


def render_balance_tab(filtered_df, monthly_data):
    """Render water balance analysis tab."""
    st.subheader("Water Balance Analysis")
    
    # Inflow vs Production vs Overflow
    monthly_data['inflow_million_m3'] = monthly_data['daily_natural_inflow_m3'] / 1e6
    monthly_data['production_million_m3'] = monthly_data['hpp_production_water_1000m3'] / 1000
    monthly_data['overflow_million_m3'] = monthly_data['overflow_1000m3'] / 1000
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=monthly_data['year_month'],
        y=monthly_data['inflow_million_m3'],
        name='Natural Inflow',
        marker_color='#2ca02c'
    ))
    fig.add_trace(go.Bar(
        x=monthly_data['year_month'],
        y=monthly_data['production_million_m3'],
        name='Production Water',
        marker_color='#1f77b4'
    ))
    fig.add_trace(go.Bar(
        x=monthly_data['year_month'],
        y=monthly_data['overflow_million_m3'],
        name='Overflow',
        marker_color='#d62728'
    ))
    
    fig.update_layout(
        title='Water Balance: Inflow vs Production vs Overflow',
        xaxis_title='Month',
        yaxis_title='Volume (Million m³)',
        barmode='group',
        hovermode='x unified',
        xaxis_tickangle=-45
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Overflow analysis
    fig = px.area(
        monthly_data,
        x='year_month',
        y='overflow_million_m3',
        title='Monthly Overflow/Spillage',
        labels={'year_month': 'Month', 'overflow_million_m3': 'Overflow (Million m³)'},
        color_discrete_sequence=['#e74c3c']
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # Water efficiency
    filtered_df['water_efficiency'] = (filtered_df['hpp_production_water_1000m3'] / 
                                       (filtered_df['daily_natural_inflow_m3'] / 1000) * 100)
    
    avg_by_month = filtered_df.groupby('month')['water_efficiency'].mean().reset_index()
    avg_by_month['month_name'] = avg_by_month['month'].map(lambda x: MONTH_NAMES[x-1])
    
    fig = px.bar(
        avg_by_month,
        x='month_name',
        y='water_efficiency',
        title='Water Utilization Efficiency by Month',
        labels={'month_name': 'Month', 'water_efficiency': 'Efficiency (%)'},
        color='water_efficiency',
        color_continuous_scale='RdYlGn'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Summary statistics
    st.markdown("---")
    st.subheader("Water Balance Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_inflow = filtered_df['daily_natural_inflow_m3'].sum() / 1e6
        st.metric("Total Inflow", f"{total_inflow:.1f} M m³")
    
    with col2:
        total_production = filtered_df['hpp_production_water_1000m3'].sum() / 1000
        st.metric("Total Production", f"{total_production:.1f} M m³")
    
    with col3:
        total_overflow = filtered_df['overflow_1000m3'].sum() / 1000
        st.metric("Total Overflow", f"{total_overflow:.1f} M m³")
    
    with col4:
        utilization = (total_production / total_inflow * 100) if total_inflow > 0 else 0
        st.metric("Overall Utilization", f"{utilization:.1f}%")
