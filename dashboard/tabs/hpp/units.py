import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from dashboard.utils.calculations import MONTH_NAMES
from dashboard.utils.hpp_config import HPPConfig

def render_units_tab(filtered_df, monthly_data, hpp_name='asomata'):
    """Render the units & operations tab - adaptable for 2 or 3 units."""
    st.subheader("Unit Comparison")
    
    # Determine which units exist
    units = _get_available_units(hpp_name, monthly_data)
    
    if len(units) < 2:
        st.info("Unit comparison not available for this HPP.")
        return
    
    # Unit production comparison
    _render_monthly_unit_production(monthly_data, units, hpp_name)
    
    # Average production by unit
    _render_unit_production_averages(filtered_df, units, hpp_name)
    
    # Operating hours analysis
    _render_operating_hours_analysis(filtered_df, monthly_data, units, hpp_name)
    
    # Inactive days analysis
    _render_inactive_days_analysis(filtered_df, units, hpp_name)
    
    # Key metrics
    _render_unit_key_metrics(filtered_df, units, hpp_name)

def _get_available_units(hpp_name, monthly_data):
    """Get list of available units with their column names."""
    units = []
    unit_names = ['I', 'II', 'III']
    
    for i, unit_num in enumerate(['unit_1_production', 'unit_2_production', 'unit_3_production']):
        prod_col = HPPConfig.get_column(hpp_name, unit_num)
        hours_col = HPPConfig.get_column(hpp_name, unit_num.replace('production', 'hours'))
        starts_col = HPPConfig.get_column(hpp_name, unit_num.replace('production', 'starts'))
        
        if prod_col and prod_col in monthly_data.columns:
            units.append({
                'name': f'Unit {unit_names[i]}',
                'production': prod_col,
                'hours': hours_col,
                'starts': starts_col,
                'color': ['#1f77b4', '#2ca02c', '#ff7f0e'][i]
            })
    
    return units

def _render_monthly_unit_production(monthly_data, units, hpp_name):
    """Render monthly production by unit."""
    fig = go.Figure()
    
    for unit in units:
        fig.add_trace(go.Bar(
            x=monthly_data['year_month'],
            y=monthly_data[unit['production']],
            name=unit['name'],
            marker_color=unit['color']
        ))
    
    fig.update_layout(
        title='Monthly Production by Unit',
        xaxis_title='Month',
        yaxis_title='Production (MWh)',
        barmode='group',
        hovermode='x unified',
        xaxis_tickangle=-45
    )
    st.plotly_chart(fig, use_container_width=True, key=f"{hpp_name}_monthly_unit_prod")

def _render_unit_production_averages(filtered_df, units, hpp_name):
    """Render average production by unit for month and year."""
    col1, col2 = st.columns(2)
    
    with col1:
        # By month
        prod_cols = [u['production'] for u in units]
        avg_unit_by_month = filtered_df.groupby('month')[prod_cols].mean().reset_index()
        avg_unit_by_month['month_name'] = avg_unit_by_month['month'].map(lambda x: MONTH_NAMES[x-1])
        
        fig = go.Figure()
        for unit in units:
            fig.add_trace(go.Bar(
                x=avg_unit_by_month['month_name'],
                y=avg_unit_by_month[unit['production']],
                name=unit['name'],
                marker_color=unit['color']
            ))
        
        fig.update_layout(
            title='Average Production by Month',
            xaxis_title='Month',
            yaxis_title='Avg Production (MWh)',
            barmode='group'
        )
        st.plotly_chart(fig, use_container_width=True, key=f"{hpp_name}_avg_prod_month")
    
    with col2:
        # By year
        avg_unit_by_year = filtered_df.groupby('year')[prod_cols].mean().reset_index()
        
        fig = go.Figure()
        for unit in units:
            fig.add_trace(go.Bar(
                x=avg_unit_by_year['year'],
                y=avg_unit_by_year[unit['production']],
                name=unit['name'],
                marker_color=unit['color']
            ))
        
        fig.update_layout(
            title='Average Daily Production by Year',
            xaxis_title='Year',
            yaxis_title='Avg Daily Production (MWh)',
            barmode='group'
        )
        st.plotly_chart(fig, use_container_width=True, key=f"{hpp_name}_avg_prod_year")

def _render_operating_hours_analysis(filtered_df, monthly_data, units, hpp_name):
    """Render operating hours analysis."""
    st.subheader("Operating Hours")
    
    # Monthly operating hours
    hours_cols = [u['hours'] for u in units if u['hours']]
    
    if hours_cols:
        fig = px.line(
            monthly_data,
            x='year_month',
            y=hours_cols,
            title='Average Daily Operating Hours',
            labels={'value': 'Hours', 'year_month': 'Month'},
            markers=True
        )
        fig.update_layout(xaxis_tickangle=-45, hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True, key=f"{hpp_name}_monthly_hours")
        
        # Average operating hours by month and year
        col1, col2 = st.columns(2)
        
        with col1:
            avg_hours_by_month = filtered_df.groupby('month')[hours_cols].mean().reset_index()
            avg_hours_by_month['month_name'] = avg_hours_by_month['month'].map(lambda x: MONTH_NAMES[x-1])
            
            fig = go.Figure()
            for unit in units:
                if unit['hours']:
                    fig.add_trace(go.Bar(
                        x=avg_hours_by_month['month_name'],
                        y=avg_hours_by_month[unit['hours']],
                        name=unit['name'],
                        marker_color=unit['color']
                    ))
            
            fig.update_layout(
                title='Average Operating Hours by Month',
                xaxis_title='Month',
                yaxis_title='Hours',
                barmode='group'
            )
            st.plotly_chart(fig, use_container_width=True, key=f"{hpp_name}_avg_hours_month")
        
        with col2:
            avg_hours_by_year = filtered_df.groupby('year')[hours_cols].mean().reset_index()
            
            fig = go.Figure()
            for unit in units:
                if unit['hours']:
                    fig.add_trace(go.Bar(
                        x=avg_hours_by_year['year'],
                        y=avg_hours_by_year[unit['hours']],
                        name=unit['name'],
                        marker_color=unit['color']
                    ))
            
            fig.update_layout(
                title='Average Operating Hours by Year',
                xaxis_title='Year',
                yaxis_title='Hours',
                barmode='group'
            )
            st.plotly_chart(fig, use_container_width=True, key=f"{hpp_name}_avg_hours_year")

def _render_inactive_days_analysis(filtered_df, units, hpp_name):
    """Render inactive days analysis."""
    st.subheader("Inactive Days Analysis")
    
    # Calculate inactive days for each unit
    for unit in units:
        if unit['hours']:
            filtered_df[f"inactive_{unit['name']}"] = (filtered_df[unit['hours']] == 0).astype(int)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # By month
        inactive_cols = [f"inactive_{u['name']}" for u in units if u['hours']]
        
        if inactive_cols:
            inactive_by_month = filtered_df.groupby('month').agg({
                **{col: 'sum' for col in inactive_cols},
                'date': 'count'
            }).reset_index()
            inactive_by_month.rename(columns={'date': 'total_days'}, inplace=True)
            
            # Calculate percentages
            for unit in units:
                if unit['hours']:
                    inactive_by_month[f"inactive_pct_{unit['name']}"] = (
                        inactive_by_month[f"inactive_{unit['name']}"] / inactive_by_month['total_days']
                    ) * 100
            
            inactive_by_month['month_name'] = inactive_by_month['month'].map(lambda x: MONTH_NAMES[x-1])
            
            fig = go.Figure()
            for unit in units:
                if unit['hours']:
                    fig.add_trace(go.Bar(
                        x=inactive_by_month['month_name'],
                        y=inactive_by_month[f"inactive_pct_{unit['name']}"],
                        name=unit['name'],
                        marker_color=unit['color']
                    ))
            
            fig.update_layout(
                title='Inactive Days by Month (%)',
                xaxis_title='Month',
                yaxis_title='Percentage (%)',
                barmode='group'
            )
            st.plotly_chart(fig, use_container_width=True, key=f"{hpp_name}_inactive_month")
    
    with col2:
        # By year
        if inactive_cols:
            inactive_by_year = filtered_df.groupby('year').agg({
                **{col: 'sum' for col in inactive_cols},
                'date': 'count'
            }).reset_index()
            inactive_by_year.rename(columns={'date': 'total_days'}, inplace=True)
            
            # Calculate percentages
            for unit in units:
                if unit['hours']:
                    inactive_by_year[f"inactive_pct_{unit['name']}"] = (
                        inactive_by_year[f"inactive_{unit['name']}"] / inactive_by_year['total_days']
                    ) * 100
            
            fig = go.Figure()
            for unit in units:
                if unit['hours']:
                    fig.add_trace(go.Bar(
                        x=inactive_by_year['year'],
                        y=inactive_by_year[f"inactive_pct_{unit['name']}"],
                        name=unit['name'],
                        marker_color=unit['color']
                    ))
            
            fig.update_layout(
                title='Inactive Days by Year (%)',
                xaxis_title='Year',
                yaxis_title='Percentage (%)',
                barmode='group'
            )
            st.plotly_chart(fig, use_container_width=True, key=f"{hpp_name}_inactive_year")

def _render_unit_key_metrics(filtered_df, units, hpp_name):
    """Render key metrics for unit operations."""
    st.subheader("Key Metrics")
    
    # Production share pie chart
    total_productions = [filtered_df[u['production']].sum() for u in units]
    unit_names = [u['name'] for u in units]
    colors = [u['color'] for u in units]
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        fig = px.pie(
            values=total_productions,
            names=unit_names,
            title='Production Share',
            color_discrete_sequence=colors
        )
        st.plotly_chart(fig, use_container_width=True, key=f"{hpp_name}_prod_share")
    
    # Metrics for each unit
    with col2:
        for unit in units:
            if unit['hours']:
                avg_hours = filtered_df[unit['hours']].mean()
                st.metric(f"Avg Hours/Day - {unit['name']}", f"{avg_hours:.2f}h")
                
                total_days = len(filtered_df)
                inactive_days = filtered_df[f"inactive_{unit['name']}"].sum()
                inactive_pct = (inactive_days / total_days * 100) if total_days > 0 else 0
                st.metric(f"Inactive Days % - {unit['name']}", f"{inactive_pct:.1f}%")
    
    with col3:
        for unit in units:
            if unit['starts']:
                total_starts = filtered_df[unit['starts']].sum()
                st.metric(f"Total Starts - {unit['name']}", f"{total_starts:.0f}")
                
                if unit['hours']:
                    total_days = len(filtered_df)
                    inactive_days = filtered_df[f"inactive_{unit['name']}"].sum()
                    active_days = total_days - inactive_days
                    starts_per_active_day = (total_starts / active_days) if active_days > 0 else 0
                    st.metric(f"Starts/Active Day - {unit['name']}", f"{starts_per_active_day:.2f}")
