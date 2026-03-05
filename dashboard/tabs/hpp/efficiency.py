import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from dashboard.utils.calculations import MONTH_NAMES

def render_efficiency_tab(filtered_df, monthly_data):
    """Render the water-to-energy efficiency tab."""
    st.subheader("Water-to-Energy Efficiency Analysis")
    
    # Render all sections
    _render_specific_consumption(filtered_df, monthly_data)
    _render_turbine_efficiency(filtered_df, monthly_data)
    _render_combined_analysis(monthly_data)
    _render_summary_metrics(filtered_df)

def _render_specific_consumption(filtered_df, monthly_data):
    """Render specific water consumption visualizations."""
    st.markdown("#### Specific Water Consumption")
    
    # Monthly time series
    fig = px.line(
        monthly_data,
        x='year_month',
        y='specific_consumption',
        title='Monthly Specific Water Consumption',
        labels={'year_month': 'Month', 'specific_consumption': 'Specific Consumption (m³/MWh)'},
        color_discrete_sequence=['#0e46ff'],
        markers=True
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # Average by month and year
    _render_metric_averages(
        filtered_df,
        'specific_consumption',
        'Specific Consumption',
        'Avg Specific Consumption (m³/MWh)',
        'Oranges'
    )

def _render_turbine_efficiency(filtered_df, monthly_data):
    """Render turbine efficiency visualizations."""
    st.markdown("#### Turbine Efficiency")
    
    # Monthly time series
    fig = px.line(
        monthly_data,
        x='year_month',
        y='turbine_efficiency_pct',
        title='Monthly Average Turbine Efficiency',
        labels={'year_month': 'Month', 'turbine_efficiency_pct': 'Turbine Efficiency (%)'},
        color_discrete_sequence=['#2ca02c'],
        markers=True
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # Average by month and year
    _render_metric_averages(
        filtered_df,
        'turbine_efficiency_pct',
        'Turbine Efficiency',
        'Avg Turbine Efficiency (%)',
        'Greens'
    )

def _render_combined_analysis(monthly_data):
    """Render combined specific consumption vs turbine efficiency analysis."""
    st.markdown("#### Combined Analysis: Specific Consumption vs Turbine Efficiency")
    
    # Monthly time series - combined with dual y-axes
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(
        go.Scatter(
            x=monthly_data['year_month'],
            y=monthly_data['specific_consumption'],
            name='Specific Consumption',
            line=dict(color='#0e46ff', width=2),
            mode='lines+markers'
        ),
        secondary_y=False
    )
    
    fig.add_trace(
        go.Scatter(
            x=monthly_data['year_month'],
            y=monthly_data['turbine_efficiency_pct'],
            name='Turbine Efficiency',
            line=dict(color='#2ca02c', width=2),
            mode='lines+markers'
        ),
        secondary_y=True
    )
    
    fig.update_layout(
        title='Monthly Specific Consumption & Turbine Efficiency',
        hovermode='x unified',
        xaxis_tickangle=-45
    )
    fig.update_xaxes(title_text="Month")
    fig.update_yaxes(title_text="Specific Consumption (m³/MWh)", secondary_y=False)
    fig.update_yaxes(title_text="Turbine Efficiency (%)", secondary_y=True)
    
    st.plotly_chart(fig, use_container_width=True)

def _render_metric_averages(filtered_df, metric, title_base, ylabel, color_scale):
    """Helper function to render average by month and year for a metric."""
    col1, col2 = st.columns(2)
    
    with col1:
        avg_by_month = filtered_df.groupby('month')[metric].mean().reset_index()
        avg_by_month['month_name'] = avg_by_month['month'].map(lambda x: MONTH_NAMES[x-1])
        
        fig = px.bar(
            avg_by_month,
            x='month_name',
            y=metric,
            title=f'Average {title_base} by Month',
            labels={'month_name': 'Month', metric: ylabel},
            color=metric,
            color_continuous_scale=color_scale
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        avg_by_year = filtered_df.groupby('year')[metric].mean().reset_index()
        
        fig = px.bar(
            avg_by_year,
            x='year',
            y=metric,
            title=f'Average {title_base} by Year',
            labels={'year': 'Year', metric: ylabel},
            color=metric,
            color_continuous_scale=color_scale
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

def _render_summary_metrics(filtered_df):
    """Render summary metrics."""
    st.markdown("---")
    st.subheader("Summary Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_specific = filtered_df['specific_consumption'].mean()
        st.metric("Avg Specific Consumption", f"{avg_specific:.2f} m³/MWh")
    
    with col2:
        min_specific = filtered_df['specific_consumption'].min()
        st.metric("Best Specific Consumption", f"{min_specific:.2f} m³/MWh")
    
    with col3:
        avg_efficiency = filtered_df['turbine_efficiency_pct'].mean()
        st.metric("Avg Turbine Efficiency", f"{avg_efficiency:.2f}%")
    
    with col4:
        max_efficiency = filtered_df['turbine_efficiency_pct'].max()
        st.metric("Best Turbine Efficiency", f"{max_efficiency:.2f}%")