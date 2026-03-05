import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

def render_comparison_tab(filtered_df, alarm_df=None):
    """Render turbine comparison tab (only for 'All Turbines' view)."""
    
    st.subheader("Turbine Comparison")
    st.markdown("Compare performance metrics across all turbines")
    
    if 'turbine_id' not in filtered_df.columns:
        st.error("Turbine ID column not found")
        return
    
    # Calculate comparison statistics with daily aggregation
    comparison_df = _calculate_comparison_stats(filtered_df)
    
    if comparison_df is None or comparison_df.empty:
        st.warning("Unable to generate comparison statistics")
        return
    
    # Performance summary table
    st.markdown("### Performance Summary")
    _render_performance_table(comparison_df, alarm_df)
    
    st.markdown("---")
    
    # Visual comparisons
    col1, col2 = st.columns(2)
    
    with col1:
        _render_energy_pie_chart(comparison_df)
    
    with col2:
        _render_energy_comparison(comparison_df)
    
    col3, col4 = st.columns(2)
    
    with col3:
        _render_power_comparison(comparison_df)
    
    with col4:
        _render_capacity_factor_comparison(comparison_df)
    
    # Power curves comparison
    st.markdown("---")
    _render_power_curves_comparison(filtered_df)


def _calculate_comparison_stats(df):
    """Calculate comparison statistics using daily aggregation."""
    
    # Ensure date column exists
    if 'date' not in df.columns and 'timestamp' in df.columns:
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
    
    # Daily aggregation per turbine
    agg_dict = {}
    if 'energy_kwh' in df.columns:
        agg_dict['energy_kwh'] = 'sum'
    if 'power_kw' in df.columns:
        agg_dict['power_kw'] = 'mean'
    if 'wind_speed' in df.columns:
        agg_dict['wind_speed'] = 'mean'
    
    if not agg_dict:
        return None
    
    daily_turbine = df.groupby(['turbine_id', 'date']).agg(agg_dict).reset_index()
    
    # Calculate statistics per turbine
    comparison_stats = []
    
    for turbine in daily_turbine['turbine_id'].unique():
        turbine_data = daily_turbine[daily_turbine['turbine_id'] == turbine]
        
        stats = {'turbine_id': turbine}
        
        if 'power_kw' in turbine_data.columns:
            stats['avg_power_kw'] = turbine_data['power_kw'].mean()
            stats['max_power_kw'] = turbine_data['power_kw'].max()
        
        if 'energy_kwh' in turbine_data.columns:
            stats['total_energy_mwh'] = turbine_data['energy_kwh'].sum() / 1000
        
        if 'wind_speed' in turbine_data.columns:
            stats['avg_wind_speed'] = turbine_data['wind_speed'].mean()
        
        # Capacity factor (assuming 3 MW rated capacity)
        if 'power_kw' in turbine_data.columns:
            RATED_CAPACITY_KW = 2000
            stats['avg_capacity_factor'] = (turbine_data['power_kw'].mean() / RATED_CAPACITY_KW) * 100
        
        comparison_stats.append(stats)
    
    return pd.DataFrame(comparison_stats)


def _render_performance_table(comparison_df, alarm_df):
    """Render performance comparison table."""
    
    # Prepare display dataframe
    display_df = comparison_df.copy()
    
    # Round numeric columns
    numeric_cols = display_df.select_dtypes(include=['float64']).columns
    for col in numeric_cols:
        display_df[col] = display_df[col].round(2)
    
    # Add alarm count if available
    if alarm_df is not None and 'turbine_id' in alarm_df.columns:
        alarm_counts = alarm_df.groupby('turbine_id').size().reset_index(name='alarm_count')
        display_df = display_df.merge(alarm_counts, on='turbine_id', how='left')
        display_df['alarm_count'] = display_df['alarm_count'].fillna(0).astype(int)
    
    # Rename columns for display
    column_rename = {
        'turbine_id': 'Turbine',
        'avg_power_kw': 'Avg Power (kW)',
        'max_power_kw': 'Max Power (kW)',
        'total_energy_mwh': 'Total Energy (MWh)',
        'avg_capacity_factor': 'Capacity Factor (%)',
        'avg_wind_speed': 'Avg Wind Speed (m/s)',
        'alarm_count': 'Alarms'
    }
    
    display_df = display_df.rename(columns=column_rename)
    
    # Select columns to display
    display_cols = [col for col in column_rename.values() if col in display_df.columns]
    
    st.dataframe(
        display_df[display_cols],
        use_container_width=True,
        hide_index=True
    )


def _render_energy_pie_chart(comparison_df):
    """Render energy production pie chart."""
    st.markdown("#### Energy Production Distribution")
    
    if 'total_energy_mwh' in comparison_df.columns:
        fig = px.pie(
            comparison_df,
            values='total_energy_mwh',
            names='turbine_id',
            title='Total Energy by Turbine',
            hole=0.3
        )
        
        fig.update_traces(
            textposition='inside',
            textinfo='percent+label',
            hovertemplate='<b>%{label}</b><br>Energy: %{value:.1f} MWh<br>Share: %{percent}<extra></extra>'
        )
        
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Energy data not available")


def _render_power_comparison(comparison_df):
    """Render average power comparison chart."""
    st.markdown("#### Average Power Output")
    
    if 'avg_power_kw' in comparison_df.columns:
        # Sort by power
        plot_df = comparison_df.sort_values('avg_power_kw', ascending=True)
        
        fig = px.bar(
            plot_df,
            x='avg_power_kw',
            y='turbine_id',
            orientation='h',
            title='Average Power Output by Turbine',
            labels={'avg_power_kw': 'Average Power (kW)', 'turbine_id': 'Turbine'},
            text='avg_power_kw'
        )
        
        fig.update_traces(texttemplate='%{text:.1f}', textposition='outside')
        fig.update_layout(height=300, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Power data not available")


def _render_energy_comparison(comparison_df):
    """Render total energy comparison chart."""
    st.markdown("#### Total Energy Production")
    
    if 'total_energy_mwh' in comparison_df.columns:
        # Sort by energy
        plot_df = comparison_df.sort_values('total_energy_mwh', ascending=True)
        
        fig = px.bar(
            plot_df,
            x='total_energy_mwh',
            y='turbine_id',
            orientation='h',
            title='Total Energy Production by Turbine',
            labels={'total_energy_mwh': 'Total Energy (MWh)', 'turbine_id': 'Turbine'},
            text='total_energy_mwh'
        )
        
        fig.update_traces(texttemplate='%{text:.1f}', textposition='outside')
        fig.update_layout(height=300, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Energy data not available")


def _render_capacity_factor_comparison(comparison_df):
    """Render capacity factor comparison chart."""
    st.markdown("#### Capacity Factor")
    
    if 'avg_capacity_factor' in comparison_df.columns:
        plot_df = comparison_df.sort_values('avg_capacity_factor', ascending=True)
        
        fig = px.bar(
            plot_df,
            x='avg_capacity_factor',
            y='turbine_id',
            orientation='h',
            title='Capacity Factor by Turbine',
            labels={'avg_capacity_factor': 'Capacity Factor (%)', 'turbine_id': 'Turbine'},
            text='avg_capacity_factor'
        )
        
        # Add reference line at 30%
        fig.add_vline(x=30, line_dash="dash", line_color="green", 
                     annotation_text="Target: 30%")
        
        fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig.update_layout(height=300, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Capacity factor data not available")


def _render_power_curves_comparison(filtered_df):
    """Render comparative power curves using daily aggregation."""
    st.markdown("### Power Curves Comparison")
    
    if 'wind_speed' not in filtered_df.columns or 'power_kw' not in filtered_df.columns:
        st.info("Required data (wind_speed, power_kw) not available")
        return
    
    if 'turbine_id' not in filtered_df.columns:
        st.info("Turbine ID not available")
        return
    
    # Daily aggregation per turbine
    if 'date' not in filtered_df.columns and 'timestamp' in filtered_df.columns:
        filtered_df['date'] = pd.to_datetime(filtered_df['timestamp']).dt.date
    
    daily_df = filtered_df.groupby(['turbine_id', 'date']).agg({
        'wind_speed': 'mean',
        'power_kw': 'mean'
    }).reset_index()
    
    # Create scatter plot with all turbines (using daily averages)
    fig = px.scatter(
        daily_df,
        x='wind_speed',
        y='power_kw',
        color='turbine_id',
        title='Power Curves - All Turbines (Daily Averages)',
        labels={'wind_speed': 'Wind Speed (m/s)', 'power_kw': 'Power (kW)', 'turbine_id': 'Turbine'},
        opacity=0.6
    )
    
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)
    
    # Binned comparison
    # Create bins
    wind_bins = pd.cut(daily_df['wind_speed'], bins=20)
    
    # Calculate average power per bin for each turbine
    binned_data = []
    for turbine in daily_df['turbine_id'].unique():
        turbine_df = daily_df[daily_df['turbine_id'] == turbine]
        turbine_binned = turbine_df.groupby(wind_bins)['power_kw'].mean().reset_index()
        turbine_binned['turbine_id'] = turbine
        turbine_binned['wind_speed_bin'] = turbine_binned['wind_speed'].apply(lambda x: x.mid)
        binned_data.append(turbine_binned)
    
    binned_df = pd.concat(binned_data, ignore_index=True)
    
    fig = px.line(
        binned_df,
        x='wind_speed_bin',
        y='power_kw',
        color='turbine_id',
        title='Binned Average Power Curves',
        labels={'wind_speed_bin': 'Wind Speed (m/s)', 'power_kw': 'Average Power (kW)', 'turbine_id': 'Turbine'},
        markers=True
    )
    
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)