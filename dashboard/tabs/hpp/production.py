import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from dashboard.utils.calculations import MONTH_NAMES
from dashboard.utils.hpp_config import HPPConfig

def render_production_tab(filtered_df, monthly_data, hpp_name):
    """Render the production tab - works for Asomata, Makrochori, and Ilarionas (if data exists)."""
    st.subheader("Production Overview")
    
    # Get column mappings
    prod_col = HPPConfig.get_column(hpp_name, 'production_total')
    peak_col = HPPConfig.get_column(hpp_name, 'peak_power')
    
    if prod_col and prod_col in monthly_data.columns:
        # Monthly total production
        _render_monthly_production(monthly_data, prod_col)
        
        # Average production by month and year
        _render_production_averages(filtered_df, prod_col)
        
        # Peak power analysis (if available)
        if peak_col and peak_col in monthly_data.columns:
            _render_peak_power_analysis(filtered_df, monthly_data, peak_col)
        
        # Distribution
        _render_production_distribution(filtered_df, prod_col)
        
        # Unit breakdown (if multi-unit)
        if HPPConfig.has_column(hpp_name, 'unit_1_production'):
            _render_unit_breakdown(monthly_data, hpp_name)
    else:
        st.info("Production data not available for this HPP.")

def _render_monthly_production(monthly_data, prod_col):
    """Render monthly production chart."""
    # Convert MWh to GWh for better readability
    monthly_data_gwh = monthly_data.copy()
    monthly_data_gwh[prod_col] = monthly_data_gwh[prod_col] / 1000
    
    fig = px.area(
        monthly_data_gwh,
        x='year_month',
        y=prod_col,
        title='Monthly Total Production',
        labels={'year_month': 'Month', prod_col: 'Production (GWh)'},
        color_discrete_sequence=['#1f77b4']
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

def _render_production_averages(filtered_df, prod_col):
    """Render production averages by month and year."""
    col1, col2 = st.columns(2)
    
    with col1:
        avg_by_month = filtered_df.groupby('month')[prod_col].mean().reset_index()
        avg_by_month['month_name'] = avg_by_month['month'].map(lambda x: MONTH_NAMES[x-1])
        
        fig = px.bar(
            avg_by_month,
            x='month_name',
            y=prod_col,
            title='Average Production by Month (Seasonality)',
            labels={'month_name': 'Month', prod_col: 'Avg Production (MWh)'},
            color=prod_col,
            color_continuous_scale='Blues'
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        avg_by_year = filtered_df.groupby('year')[prod_col].mean().reset_index()
        
        fig = px.bar(
            avg_by_year,
            x='year',
            y=prod_col,
            title='Average Daily Production by Year',
            labels={'year': 'Year', prod_col: 'Avg Daily Production (MWh)'},
            color=prod_col,
            color_continuous_scale='Viridis'
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

def _render_peak_power_analysis(filtered_df, monthly_data, peak_col):
    """Render peak power analysis."""
    st.subheader("Peak Power Analysis")
    
    # Monthly peak power
    fig = px.line(
        monthly_data,
        x='year_month',
        y=peak_col,
        title='Monthly Peak Power',
        labels={'year_month': 'Month', peak_col: 'Peak Power (MW)'},
        color_discrete_sequence=['#ff7f0e'],
        markers=True
    )
    fig.update_layout(hovermode='x unified', xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # Average peak by month and year
    col1, col2 = st.columns(2)
    
    with col1:
        avg_peak_by_month = filtered_df.groupby('month')[peak_col].mean().reset_index()
        avg_peak_by_month['month_name'] = avg_peak_by_month['month'].map(lambda x: MONTH_NAMES[x-1])
        
        fig = px.bar(
            avg_peak_by_month,
            x='month_name',
            y=peak_col,
            title='Average Peak Power by Month',
            labels={'month_name': 'Month', peak_col: 'Avg Peak Power (MW)'},
            color=peak_col,
            color_continuous_scale='Oranges'
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        avg_peak_by_year = filtered_df.groupby('year')[peak_col].mean().reset_index()
        
        fig = px.bar(
            avg_peak_by_year,
            x='year',
            y=peak_col,
            title='Average Peak Power by Year',
            labels={'year': 'Year', peak_col: 'Avg Peak Power (MW)'},
            color=peak_col,
            color_continuous_scale='Reds'
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

def _render_production_distribution(filtered_df, prod_col):
    """Render production distribution histogram."""
    fig = px.histogram(
        filtered_df,
        x=prod_col,
        nbins=40,
        title='Daily Production Distribution',
        labels={prod_col: 'Production (MWh)'},
        color_discrete_sequence=['#2ca02c']
    )
    
    fig.update_traces(
        marker_line_color='#1a7a1a',
        marker_line_width=1.5,
        opacity=0.75
    )
    
    fig.update_layout(
        bargap=0.05,
        yaxis_title='Number of Days',
        hovermode='x',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=True, gridcolor='lightgray'),
        yaxis=dict(showgrid=True, gridcolor='lightgray')
    )
    
    st.plotly_chart(fig, use_container_width=True)

def _render_unit_breakdown(monthly_data, hpp_name):
    """Render unit production breakdown for multi-unit plants."""
    unit_cols = []
    unit_names = []
    
    for i, unit_num in enumerate(['unit_1_production', 'unit_2_production', 'unit_3_production'], 1):
        col = HPPConfig.get_column(hpp_name, unit_num)
        if col and col in monthly_data.columns:
            unit_cols.append(col)
            unit_names.append(f'Unit {["I", "II", "III"][i-1]}')
    
    if len(unit_cols) > 1:
        st.subheader("Production by Unit")
        
        fig = go.Figure()
        colors = ['#1f77b4', '#2ca02c', '#ff7f0e']
        
        for col, name, color in zip(unit_cols, unit_names, colors[:len(unit_cols)]):
            fig.add_trace(go.Bar(
                x=monthly_data['year_month'],
                y=monthly_data[col],
                name=name,
                marker_color=color
            ))
        
        fig.update_layout(
            title='Monthly Production by Unit (Stacked)' if len(unit_cols) > 2 else 'Monthly Production by Unit',
            xaxis_title='Month',
            yaxis_title='Production (MWh)',
            barmode='stack' if len(unit_cols) > 2 else 'group',
            hovermode='x unified',
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig, use_container_width=True)
