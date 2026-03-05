import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from dashboard.utils.calculations import MONTH_NAMES

def render_water_management_tab(filtered_df, monthly_data):
    """Render the water management tab."""
    st.subheader("Water Management Analysis")
    
    # Render all sections
    _render_reservoir_storage(filtered_df, monthly_data)
    _render_asomata_inflow(filtered_df, monthly_data)
    _render_sfikia_pumped_upstream(filtered_df, monthly_data)
    _render_regulating_lake_storage(filtered_df, monthly_data)
    _render_production_water_consumption(filtered_df, monthly_data)
    _render_lake_losses(filtered_df, monthly_data)
    _render_summary_metrics(filtered_df)

def _render_reservoir_storage(filtered_df, monthly_data):
    """Render reservoir storage visualizations."""
    st.markdown("#### Reservoir Storage")
    
    # Monthly time series
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Reservoir Water Level', 'Reservoir Water Content'),
        vertical_spacing=0.15,
        specs=[[{"secondary_y": False}], [{"secondary_y": False}]]
    )
    
    fig.add_trace(
        go.Scatter(
            x=monthly_data['year_month'],
            y=monthly_data['reservoir_water_level_m'],
            name='Water Level',
            line=dict(color='#17becf', width=2),
            mode='lines+markers'
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=monthly_data['year_month'],
            y=monthly_data['reservoir_water_content_1000m3'],
            name='Water Content',
            line=dict(color='#1f77b4', width=2),
            mode='lines+markers'
        ),
        row=2, col=1
    )
    
    fig.update_xaxes(tickangle=-45)
    fig.update_yaxes(title_text="Water Level (m)", row=1, col=1)
    fig.update_yaxes(title_text="Water Content (1000 m³)", row=2, col=1)
    fig.update_layout(height=600, showlegend=False, hovermode='x unified')
    st.plotly_chart(fig, use_container_width=True)
    
    # Average by month and year
    _render_dual_axis_averages(
        filtered_df,
        ['reservoir_water_level_m', 'reservoir_water_content_1000m3'],
        'Reservoir Storage',
        '#17becf',
        '#1f77b4',
        'Water Level (m)',
        'Water Content (1000 m³)'
    )

def _render_asomata_inflow(filtered_df, monthly_data):
    """Render Asomata inflow visualizations."""
    st.markdown("#### Asomata Inflow")
    st.info("**Calculation:** Asomata Inflow = Water Saved in Lake + Production Water Consumption")
    st.markdown("*Note: Asomata HPP is downstream of Polyfyto and Sfikia HPPs*")
    
    # Monthly time series
    fig = px.line(
        monthly_data,
        x='year_month',
        y='asomata_inflow_1000m3',
        title='Monthly Asomata Inflow',
        labels={'year_month': 'Month', 'asomata_inflow_1000m3': 'Inflow (1000 m³)'},
        color_discrete_sequence=['#2ca02c'],
        markers=True
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # Average by month and year
    _render_single_metric_averages(
        filtered_df,
        'asomata_inflow_1000m3',
        'Asomata Inflow',
        'Avg Inflow (1000 m³)',
        'Greens'
    )

def _render_sfikia_pumped_upstream(filtered_df, monthly_data):
    """Render Sfikia pumped upstream visualizations."""
    st.markdown("#### Sfikia Pumped Back Upstream")
    
    # Monthly time series
    fig = px.line(
        monthly_data,
        x='year_month',
        y='sfikia_pumped_upstream_1000m3',
        title='Monthly Sfikia Pumped Back Upstream',
        labels={'year_month': 'Month', 'sfikia_pumped_upstream_1000m3': 'Pumped Back (1000 m³)'},
        color_discrete_sequence=['#d62728'],
        markers=True
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # Average by month and year
    _render_single_metric_averages(
        filtered_df,
        'sfikia_pumped_upstream_1000m3',
        'Sfikia Pumped Back',
        'Avg Pumped Back (1000 m³)',
        'Reds'
    )

def _render_regulating_lake_storage(filtered_df, monthly_data):
    """Render regulating lake storage visualizations."""
    st.markdown("#### Regulating Lake Storage")
    
    # Monthly time series
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Regulating Lake Water Level', 'Regulating Lake Water Content'),
        vertical_spacing=0.15,
        specs=[[{"secondary_y": False}], [{"secondary_y": False}]]
    )
    
    fig.add_trace(
        go.Scatter(
            x=monthly_data['year_month'],
            y=monthly_data['regulating_lake_water_level_m'],
            name='Water Level',
            line=dict(color='#bcbd22', width=2),
            mode='lines+markers'
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=monthly_data['year_month'],
            y=monthly_data['regulating_lake_water_content_1000m3'],
            name='Water Content',
            line=dict(color='#8c564b', width=2),
            mode='lines+markers'
        ),
        row=2, col=1
    )
    
    fig.update_xaxes(tickangle=-45)
    fig.update_yaxes(title_text="Water Level (m)", row=1, col=1)
    fig.update_yaxes(title_text="Water Content (1000 m³)", row=2, col=1)
    fig.update_layout(height=600, showlegend=False, hovermode='x unified')
    st.plotly_chart(fig, use_container_width=True)
    
    # Average by month and year
    _render_dual_axis_averages(
        filtered_df,
        ['regulating_lake_water_level_m', 'regulating_lake_water_content_1000m3'],
        'Regulating Lake Storage',
        '#bcbd22',
        '#8c564b',
        'Water Level (m)',
        'Water Content (1000 m³)'
    )

def _render_production_water_consumption(filtered_df, monthly_data):
    """Render production water consumption visualizations."""
    st.markdown("#### Production Water Consumption")
    
    # Monthly time series
    fig = px.line(
        monthly_data,
        x='year_month',
        y='production_water_consumption_1000m3',
        title='Monthly Production Water Consumption',
        labels={'year_month': 'Month', 'production_water_consumption_1000m3': 'Water Consumption (1000 m³)'},
        color_discrete_sequence=['#e377c2'],
        markers=True
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # Average by month and year
    _render_single_metric_averages(
        filtered_df,
        'production_water_consumption_1000m3',
        'Water Consumption',
        'Avg Water Consumption (1000 m³)',
        'Pinkyl'
    )

def _render_lake_losses(filtered_df, monthly_data):
    """Render lake losses visualizations."""
    st.markdown("#### Lake Losses")
    
    # Monthly time series
    fig = px.line(
        monthly_data,
        x='year_month',
        y='lake_losses_1000m3',
        title='Monthly Lake Losses',
        labels={'year_month': 'Month', 'lake_losses_1000m3': 'Lake Losses (1000 m³)'},
        color_discrete_sequence=['#7f7f7f'],
        markers=True
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # Average by month and year
    _render_single_metric_averages(
        filtered_df,
        'lake_losses_1000m3',
        'Lake Losses',
        'Avg Lake Losses (1000 m³)',
        'Greys'
    )

def _render_single_metric_averages(filtered_df, metric, title_base, ylabel, color_scale):
    """Helper function to render average by month and year for a single metric."""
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

def _render_dual_axis_averages(filtered_df, metrics, title_base, color1, color2, ylabel1, ylabel2):
    """Helper function to render dual-axis averages by month and year."""
    col1, col2 = st.columns(2)
    
    with col1:
        avg_by_month = filtered_df.groupby('month')[metrics].mean().reset_index()
        avg_by_month['month_name'] = avg_by_month['month'].map(lambda x: MONTH_NAMES[x-1])
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(
            go.Bar(
                x=avg_by_month['month_name'],
                y=avg_by_month[metrics[0]],
                name=ylabel1,
                marker_color=color1
            ),
            secondary_y=False
        )
        fig.add_trace(
            go.Scatter(
                x=avg_by_month['month_name'],
                y=avg_by_month[metrics[1]],
                name=ylabel2,
                line=dict(color=color2, width=3),
                mode='lines+markers'
            ),
            secondary_y=True
        )
        fig.update_layout(
            title=f'Average {title_base} by Month',
            hovermode='x unified'
        )
        fig.update_yaxes(title_text=ylabel1, secondary_y=False)
        fig.update_yaxes(title_text=ylabel2, secondary_y=True)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        avg_by_year = filtered_df.groupby('year')[metrics].mean().reset_index()
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(
            go.Bar(
                x=avg_by_year['year'],
                y=avg_by_year[metrics[0]],
                name=ylabel1,
                marker_color=color1
            ),
            secondary_y=False
        )
        fig.add_trace(
            go.Scatter(
                x=avg_by_year['year'],
                y=avg_by_year[metrics[1]],
                name=ylabel2,
                line=dict(color=color2, width=3),
                mode='lines+markers'
            ),
            secondary_y=True
        )
        fig.update_layout(
            title=f'Average {title_base} by Year',
            hovermode='x unified'
        )
        fig.update_yaxes(title_text=ylabel1, secondary_y=False)
        fig.update_yaxes(title_text=ylabel2, secondary_y=True)
        st.plotly_chart(fig, use_container_width=True)

def _render_summary_metrics(filtered_df):
    """Render summary metrics."""
    st.markdown("---")
    st.subheader("Summary Metrics")
    
    # Calculate yearly averages for inflows and capacity
    avg_asomata_inflow_per_year = filtered_df['asomata_inflow_1000m3'].sum() / len(filtered_df.groupby('year'))
    avg_losses_per_year = filtered_df['lake_losses_1000m3'].sum() / len(filtered_df.groupby('year'))
    avg_specific_consumption = filtered_df['specific_consumption'].mean()
    
    # Calculate MWh capacity per year
    asomata_mwh_capacity_per_year = avg_asomata_inflow_per_year / avg_specific_consumption if avg_specific_consumption > 0 else 0
    losses_mwh_capacity_per_year = avg_losses_per_year / avg_specific_consumption if avg_specific_consumption > 0 else 0
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_res_level = filtered_df['reservoir_water_level_m'].mean()
        avg_lake_level = filtered_df['regulating_lake_water_level_m'].mean()
        st.metric("Avg Reservoir Level", f"{avg_res_level:.1f} m")
        st.metric("Avg Regulating Lake Level", f"{avg_lake_level:.1f} m")
    
    with col2:
        st.metric("Avg Asomata Inflow/Year", f"{avg_asomata_inflow_per_year:.0f}k m³")
        st.metric("Asomata GWh Capacity/Year", f"{asomata_mwh_capacity_per_year/1000:.1f} GWh")
    
    with col3:
        st.metric("Avg Losses/Year", f"{avg_losses_per_year:.0f}k m³")
        st.metric("Losses GWh Equivalent/Year", f"{losses_mwh_capacity_per_year/1000:.2f} GWh")
