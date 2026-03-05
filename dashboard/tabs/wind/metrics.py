import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def render_metrics_tab(filtered_df, turbine_id=None):
    """Render metrics analysis tab with grouped visualizations."""
    
    if turbine_id:
        st.subheader(f"Turbine {turbine_id} - Metrics Analysis")
    else:
        st.subheader("Wind Farm - Metrics Analysis")
    
    st.markdown("Metrics are organized by measurement category. Expand each section to view visualizations.")
    
    # Group 1: Energy & Power
    with st.expander("Energy & Power", expanded=True):
        _render_energy_power_section(filtered_df, turbine_id)
    
    # Group 2: Wind Conditions
    with st.expander("Wind Conditions", expanded=True):
        _render_wind_conditions_section(filtered_df, turbine_id)
    
    # Group 3: Mechanical
    with st.expander("Mechanical", expanded=True):
        _render_mechanical_section(filtered_df, turbine_id)
    
    # Group 4: Generator
    with st.expander("Generator", expanded=True):
        _render_generator_section(filtered_df, turbine_id)
    
    # Group 5: Grid Connection
    with st.expander("Grid Connection", expanded=True):
        _render_grid_section(filtered_df, turbine_id)
    
    # Group 6: Temperatures
    with st.expander("Temperatures", expanded=True):
        _render_temperature_section(filtered_df, turbine_id)


def _render_energy_power_section(df, turbine_id=None):
    """Render energy and power metrics with proper daily aggregation and periodicity analysis."""
    st.markdown("### Energy Production & Power Output")
    
    # Aggregate to daily level for all visualizations
    if 'date' not in df.columns and 'timestamp' in df.columns:
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
    
    # Daily aggregation
    agg_dict = {'energy_kwh': 'sum'}
    if 'power_kw' in df.columns:
        agg_dict['power_kw'] = 'mean'
    if 'reactive_power_kvar' in df.columns:
        agg_dict['reactive_power_kvar'] = 'mean'
    
    daily_agg = df.groupby('date').agg(agg_dict).reset_index()
    
    # Convert to proper datetime for plotting
    daily_agg['date'] = pd.to_datetime(daily_agg['date'])
    daily_agg['energy_mwh'] = daily_agg['energy_kwh'] / 1000
    
    # Single energy chart (first row)
    st.markdown("#### Daily Energy Production")
    fig = px.bar(
        daily_agg,
        x='date',
        y='energy_mwh',
        title='Daily Energy Production (MWh)',
        labels={'energy_mwh': 'Energy (MWh)', 'date': 'Date'}
    )
    fig.update_layout(height=350, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    
    # Periodicity Analysis
    st.markdown("### Periodicity Analysis")
    
    # Add temporal features
    daily_agg['month'] = daily_agg['date'].dt.month
    daily_agg['year'] = daily_agg['date'].dt.year
    
    # For hourly analysis, use raw data aggregated by hour
    hourly_agg = None
    if 'timestamp' in df.columns:
        df['hour'] = pd.to_datetime(df['timestamp']).dt.hour
        hourly_agg = df.groupby('hour')['energy_kwh'].mean().reset_index()
        hourly_agg['energy_mwh'] = hourly_agg['energy_kwh'] / 1000
    
    col1, col2, col3 = st.columns(3)
    
    # 24-Hour Pattern (Hourly Average)
    with col1:
        if hourly_agg is not None and len(hourly_agg) > 0:
            fig = px.bar(
                hourly_agg,
                x='hour',
                y='energy_mwh',
                title='Average Energy by Hour of Day',
                labels={'energy_mwh': 'Avg Energy (MWh)', 'hour': 'Hour'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    # 12-Month Pattern (Monthly Average)
    with col2:
        monthly_agg = daily_agg.groupby('month')['energy_mwh'].mean().reset_index()
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        monthly_agg['month_name'] = monthly_agg['month'].apply(lambda x: month_names[x-1])
        
        fig = px.bar(
            monthly_agg,
            x='month_name',
            y='energy_mwh',
            title='Average Daily Energy by Month',
            labels={'energy_mwh': 'Avg Daily Energy (MWh)', 'month_name': 'Month'}
        )
        fig.update_layout(height=300, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    # Yearly Average
    with col3:
        yearly_agg = daily_agg.groupby('year')['energy_mwh'].mean().reset_index()
        
        fig = px.bar(
            yearly_agg,
            x='year',
            y='energy_mwh',
            title='Average Daily Energy by Year',
            labels={'energy_mwh': 'Average Energy (MWh)', 'year': 'Year'}
        )
        fig.update_layout(height=300, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    # Power Analysis (Daily Aggregated)
    if 'power_kw' in daily_agg.columns:
        st.markdown("### Power Output Analysis")
        
        col4, col5 = st.columns(2)
        
        with col4:
            # Daily average power over time
            fig = px.line(
                daily_agg,
                x='date',
                y='power_kw',
                title='Daily Average Power Output',
                labels={'power_kw': 'Avg Power (kW)', 'date': 'Date'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col5:
            # Power distribution (using daily averages)
            fig = px.histogram(
                daily_agg,
                x='power_kw',
                nbins=50,
                title='Daily Average Power Distribution',
                labels={'power_kw': 'Avg Power (kW)'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    # Active vs Reactive Power (Daily Aggregated)
    if 'power_kw' in daily_agg.columns and 'reactive_power_kvar' in daily_agg.columns:
        st.markdown("#### Active vs Reactive Power (Daily Averages)")
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily_agg['power_kw'],
            y=daily_agg['reactive_power_kvar'],
            mode='markers',
            marker=dict(size=5, opacity=0.6),
            name='Daily Averages',
            text=daily_agg['date'].dt.strftime('%Y-%m-%d'),
            hovertemplate='<b>%{text}</b><br>Active: %{x:.1f} kW<br>Reactive: %{y:.1f} kVAR<extra></extra>'
        ))
        
        fig.update_layout(
            title='Active vs Reactive Power',
            xaxis_title='Active Power (kW)',
            yaxis_title='Reactive Power (kVAR)',
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)


def _render_wind_conditions_section(df, turbine_id=None):
    """Render wind condition metrics with daily aggregation and periodicity."""
    st.markdown("### Wind Speed & Direction")
    
    # Prepare daily aggregation
    if 'date' not in df.columns and 'timestamp' in df.columns:
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
    
    agg_dict = {}
    if 'wind_speed' in df.columns:
        agg_dict['wind_speed'] = 'mean'
    if 'power_kw' in df.columns:
        agg_dict['power_kw'] = 'mean'
    
    daily_agg = df.groupby('date').agg(agg_dict).reset_index()
    daily_agg['date'] = pd.to_datetime(daily_agg['date'])
    
    col1, col2 = st.columns(2)
    
    # Wind speed time series (daily average)
    with col1:
        if 'wind_speed' in daily_agg.columns:
            fig = px.line(
                daily_agg,
                x='date',
                y='wind_speed',
                title='Daily Average Wind Speed',
                labels={'wind_speed': 'Avg Wind Speed (m/s)', 'date': 'Date'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    # Wind speed distribution (daily averages)
    with col2:
        if 'wind_speed' in daily_agg.columns:
            fig = px.histogram(
                daily_agg,
                x='wind_speed',
                nbins=50,
                title='Daily Average Wind Speed Distribution',
                labels={'wind_speed': 'Avg Wind Speed (m/s)'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    # Wind Speed Periodicity Analysis
    if 'wind_speed' in df.columns and 'timestamp' in df.columns:
        st.markdown("### Wind Speed Periodicity")
        
        # Add temporal features
        daily_agg['month'] = daily_agg['date'].dt.month
        daily_agg['year'] = daily_agg['date'].dt.year
        
        # Hourly analysis
        df['hour'] = pd.to_datetime(df['timestamp']).dt.hour
        hourly_wind = df.groupby('hour')['wind_speed'].mean().reset_index()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            fig = px.bar(
                hourly_wind,
                x='hour',
                y='wind_speed',
                title='Average Wind Speed by Hour',
                labels={'wind_speed': 'Avg Wind Speed (m/s)', 'hour': 'Hour'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            monthly_wind = daily_agg.groupby('month')['wind_speed'].mean().reset_index()
            month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                          'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            monthly_wind['month_name'] = monthly_wind['month'].apply(lambda x: month_names[x-1])
            
            fig = px.bar(
                monthly_wind,
                x='month_name',
                y='wind_speed',
                title='Average Wind Speed by Month',
                labels={'wind_speed': 'Avg Wind Speed (m/s)', 'month_name': 'Month'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col3:
            yearly_wind = daily_agg.groupby('year')['wind_speed'].mean().reset_index()
            
            fig = px.bar(
                yearly_wind,
                x='year',
                y='wind_speed',
                title='Average Wind Speed by Year',
                labels={'wind_speed': 'Avg Wind Speed (m/s)', 'year': 'Year'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    # Wind rose and power curve
    col3, col4 = st.columns(2)
    
    with col3:
        if 'wind_direction' in df.columns and 'wind_speed' in df.columns:
            # Wind rose (polar bar chart) - use all data for direction analysis
            wind_data = df[['wind_direction', 'wind_speed']].dropna()
            
            # Define 16 compass sectors with proper degree ranges
            sector_size = 360 / 16  # 22.5 degrees per sector
            
            def assign_direction_sector(deg):
                """Assign wind direction (0-360°) to compass sector."""
                adjusted = (deg + sector_size / 2) % 360
                sector_idx = int(adjusted / sector_size)
                
                sectors = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE',
                          'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
                return sectors[sector_idx]
            
            wind_data['direction_bin'] = wind_data['wind_direction'].apply(assign_direction_sector)
            
            # Calculate average wind speed per direction
            wind_summary = wind_data.groupby('direction_bin')['wind_speed'].mean().reset_index()
            
            # Sort by direction order for proper display
            direction_order = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE',
                             'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
            wind_summary['direction_bin'] = pd.Categorical(wind_summary['direction_bin'], 
                                                           categories=direction_order, 
                                                           ordered=True)
            wind_summary = wind_summary.sort_values('direction_bin')
            
            fig = go.Figure(go.Barpolar(
                r=wind_summary['wind_speed'],
                theta=wind_summary['direction_bin'].astype(str),
                marker_color=wind_summary['wind_speed'],
                marker_colorscale='Viridis',
                hovertemplate='<b>%{theta}</b><br>Avg Speed: %{r:.1f} m/s<extra></extra>'
            ))
            
            fig.update_layout(
                title='Wind Rose (Avg Speed by Direction)',
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        showticklabels=True,
                        angle=45  # Rotate radial axis labels
                    ),
                    angularaxis=dict(
                        direction='clockwise',
                        rotation=90
                    )
                ),
                height=400,
                margin=dict(t=80, b=40, l=40, r=40)
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        if 'wind_speed' in daily_agg.columns and 'power_kw' in daily_agg.columns:
            fig = px.scatter(
                daily_agg,
                x='wind_speed',
                y='power_kw',
                title='Power Curve (Daily Averages)',
                labels={'wind_speed': 'Avg Wind Speed (m/s)', 'power_kw': 'Avg Power (kW)'},
                opacity=0.6
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)


def _render_mechanical_section(df, turbine_id=None):
    """Render mechanical metrics with daily aggregation."""
    st.markdown("### Mechanical Components")
    
    # Daily aggregation
    if 'date' not in df.columns and 'timestamp' in df.columns:
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
    
    # Check if we're viewing all turbines or single turbine
    is_all_turbines = turbine_id is None and 'turbine_id' in df.columns
    
    if is_all_turbines:
        # Aggregate per turbine per day
        agg_dict = {}
        if 'pitch_angle' in df.columns:
            agg_dict['pitch_angle'] = 'mean'
        if 'rotor_rpm' in df.columns:
            agg_dict['rotor_rpm'] = 'mean'
        if 'nacelle_direction' in df.columns:
            agg_dict['nacelle_direction'] = 'mean'
        if 'wind_direction' in df.columns:
            agg_dict['wind_direction'] = 'mean'
        if 'gear_bearing_temp' in df.columns:
            agg_dict['gear_bearing_temp'] = 'mean'
        if 'gear_oil_temp' in df.columns:
            agg_dict['gear_oil_temp'] = 'mean'
        
        daily_agg = df.groupby(['date', 'turbine_id']).agg(agg_dict).reset_index()
        daily_agg['date'] = pd.to_datetime(daily_agg['date'])
    else:
        # Single turbine - aggregate only by date
        agg_dict = {}
        if 'pitch_angle' in df.columns:
            agg_dict['pitch_angle'] = 'mean'
        if 'rotor_rpm' in df.columns:
            agg_dict['rotor_rpm'] = 'mean'
        if 'nacelle_direction' in df.columns:
            agg_dict['nacelle_direction'] = 'mean'
        if 'wind_direction' in df.columns:
            agg_dict['wind_direction'] = 'mean'
        if 'gear_bearing_temp' in df.columns:
            agg_dict['gear_bearing_temp'] = 'mean'
        if 'gear_oil_temp' in df.columns:
            agg_dict['gear_oil_temp'] = 'mean'
        
        daily_agg = df.groupby('date').agg(agg_dict).reset_index()
        daily_agg['date'] = pd.to_datetime(daily_agg['date'])
    
    col1, col2 = st.columns(2)
    
    # Pitch angle
    with col1:
        if 'pitch_angle' in daily_agg.columns:
            if is_all_turbines:
                fig = px.line(
                    daily_agg,
                    x='date',
                    y='pitch_angle',
                    color='turbine_id',
                    title='Daily Average Blade Pitch Angle',
                    labels={'pitch_angle': 'Pitch Angle (°)', 'date': 'Date', 'turbine_id': 'Turbine'}
                )
            else:
                fig = px.line(
                    daily_agg,
                    x='date',
                    y='pitch_angle',
                    title='Daily Average Blade Pitch Angle',
                    labels={'pitch_angle': 'Pitch Angle (°)', 'date': 'Date'}
                )
                fig.update_layout(showlegend=False)
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
    
    # Rotor RPM
    with col2:
        if 'rotor_rpm' in daily_agg.columns:
            if is_all_turbines:
                fig = px.line(
                    daily_agg,
                    x='date',
                    y='rotor_rpm',
                    color='turbine_id',
                    title='Daily Average Rotor Speed',
                    labels={'rotor_rpm': 'Rotor RPM', 'date': 'Date', 'turbine_id': 'Turbine'}
                )
            else:
                fig = px.line(
                    daily_agg,
                    x='date',
                    y='rotor_rpm',
                    title='Daily Average Rotor Speed',
                    labels={'rotor_rpm': 'Rotor RPM', 'date': 'Date'}
                )
                fig.update_layout(showlegend=False)
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
    
    # Gearbox temperatures
    col3, col4 = st.columns(2)
    
    with col3:
        if 'nacelle_direction' in daily_agg.columns and 'wind_direction' in daily_agg.columns:
            if is_all_turbines:
                fig = px.scatter(
                    daily_agg,
                    x='wind_direction',
                    y='nacelle_direction',
                    color='turbine_id',
                    title='Nacelle Alignment vs Wind Direction (Daily Avg)',
                    labels={'wind_direction': 'Wind Direction (°)', 'nacelle_direction': 'Nacelle Direction (°)', 'turbine_id': 'Turbine'},
                    opacity=0.6
                )
            else:
                fig = px.scatter(
                    daily_agg,
                    x='wind_direction',
                    y='nacelle_direction',
                    title='Nacelle Alignment vs Wind Direction (Daily Avg)',
                    labels={'wind_direction': 'Wind Direction (°)', 'nacelle_direction': 'Nacelle Direction (°)'},
                    opacity=0.6
                )
                fig.update_layout(showlegend=False)
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        if 'gear_bearing_temp' in daily_agg.columns and 'gear_oil_temp' in daily_agg.columns:
            if is_all_turbines:
                # Create separate lines for each turbine's bearing and oil temps
                fig = go.Figure()
                for turbine in daily_agg['turbine_id'].unique():
                    turbine_data = daily_agg[daily_agg['turbine_id'] == turbine]
                    fig.add_trace(go.Scatter(
                        x=turbine_data['date'],
                        y=turbine_data['gear_bearing_temp'],
                        mode='lines',
                        name=f'{turbine} Bearing',
                        line=dict(dash='solid')
                    ))
                    fig.add_trace(go.Scatter(
                        x=turbine_data['date'],
                        y=turbine_data['gear_oil_temp'],
                        mode='lines',
                        name=f'{turbine} Oil',
                        line=dict(dash='dash')
                    ))
            else:
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=daily_agg['date'],
                    y=daily_agg['gear_bearing_temp'],
                    mode='lines',
                    name='Bearing Temp'
                ))
                fig.add_trace(go.Scatter(
                    x=daily_agg['date'],
                    y=daily_agg['gear_oil_temp'],
                    mode='lines',
                    name='Oil Temp'
                ))
            
            fig.update_layout(
                title='Gearbox Temperatures (Daily Avg)',
                xaxis_title='Date',
                yaxis_title='Temperature (°C)',
                height=300
            )
            st.plotly_chart(fig, use_container_width=True)


def _render_generator_section(df, turbine_id=None):
    """Render generator metrics with daily aggregation."""
    st.markdown("### Generator Performance")
    
    # Daily aggregation
    if 'date' not in df.columns and 'timestamp' in df.columns:
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
    
    # Check if we're viewing all turbines or single turbine
    is_all_turbines = turbine_id is None and 'turbine_id' in df.columns
    
    if is_all_turbines:
        # Aggregate per turbine per day
        agg_dict = {}
        if 'generator_rpm' in df.columns:
            agg_dict['generator_rpm'] = 'mean'
        if 'power_kw' in df.columns:
            agg_dict['power_kw'] = 'mean'
        if 'generator_phase1_temp' in df.columns:
            agg_dict['generator_phase1_temp'] = 'mean'
        if 'generator_phase2_temp' in df.columns:
            agg_dict['generator_phase2_temp'] = 'mean'
        if 'generator_phase3_temp' in df.columns:
            agg_dict['generator_phase3_temp'] = 'mean'
        if 'generator_bearing_temp' in df.columns:
            agg_dict['generator_bearing_temp'] = 'mean'
        
        daily_agg = df.groupby(['date', 'turbine_id']).agg(agg_dict).reset_index()
        daily_agg['date'] = pd.to_datetime(daily_agg['date'])
    else:
        # Single turbine
        agg_dict = {}
        if 'generator_rpm' in df.columns:
            agg_dict['generator_rpm'] = 'mean'
        if 'power_kw' in df.columns:
            agg_dict['power_kw'] = 'mean'
        if 'generator_phase1_temp' in df.columns:
            agg_dict['generator_phase1_temp'] = 'mean'
        if 'generator_phase2_temp' in df.columns:
            agg_dict['generator_phase2_temp'] = 'mean'
        if 'generator_phase3_temp' in df.columns:
            agg_dict['generator_phase3_temp'] = 'mean'
        if 'generator_bearing_temp' in df.columns:
            agg_dict['generator_bearing_temp'] = 'mean'
        
        daily_agg = df.groupby('date').agg(agg_dict).reset_index()
        daily_agg['date'] = pd.to_datetime(daily_agg['date'])
    
    col1, col2 = st.columns(2)
    
    # Generator RPM
    with col1:
        if 'generator_rpm' in daily_agg.columns:
            if is_all_turbines:
                fig = px.line(
                    daily_agg,
                    x='date',
                    y='generator_rpm',
                    color='turbine_id',
                    title='Daily Average Generator Speed',
                    labels={'generator_rpm': 'Generator RPM', 'date': 'Date', 'turbine_id': 'Turbine'}
                )
            else:
                fig = px.line(
                    daily_agg,
                    x='date',
                    y='generator_rpm',
                    title='Daily Average Generator Speed',
                    labels={'generator_rpm': 'Generator RPM', 'date': 'Date'}
                )
                fig.update_layout(showlegend=False)
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
    
    # Power vs Generator RPM
    with col2:
        if 'generator_rpm' in daily_agg.columns and 'power_kw' in daily_agg.columns:
            if is_all_turbines:
                fig = px.scatter(
                    daily_agg,
                    x='generator_rpm',
                    y='power_kw',
                    color='turbine_id',
                    title='Power vs Generator Speed (Daily Avg)',
                    labels={'generator_rpm': 'Generator RPM', 'power_kw': 'Power (kW)', 'turbine_id': 'Turbine'},
                    opacity=0.6
                )
            else:
                fig = px.scatter(
                    daily_agg,
                    x='generator_rpm',
                    y='power_kw',
                    title='Power vs Generator Speed (Daily Avg)',
                    labels={'generator_rpm': 'Generator RPM', 'power_kw': 'Power (kW)'},
                    opacity=0.6
                )
                fig.update_layout(showlegend=False)
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
    
    # Generator phase temperatures
    if all(col in daily_agg.columns for col in ['generator_phase1_temp', 'generator_phase2_temp', 'generator_phase3_temp']):
        st.markdown("#### Generator Phase Temperatures (Daily Averages)")
        
        if is_all_turbines:
            # Create separate lines for each turbine's phases
            fig = go.Figure()
            colors = {'phase1': 'red', 'phase2': 'green', 'phase3': 'blue'}
            
            for turbine in daily_agg['turbine_id'].unique():
                turbine_data = daily_agg[daily_agg['turbine_id'] == turbine]
                fig.add_trace(go.Scatter(
                    x=turbine_data['date'],
                    y=turbine_data['generator_phase1_temp'],
                    mode='lines',
                    name=f'{turbine} P1',
                    line=dict(color=colors['phase1'], dash='solid' if turbine == 'KR01' else 'dash')
                ))
                fig.add_trace(go.Scatter(
                    x=turbine_data['date'],
                    y=turbine_data['generator_phase2_temp'],
                    mode='lines',
                    name=f'{turbine} P2',
                    line=dict(color=colors['phase2'], dash='solid' if turbine == 'KR01' else 'dash')
                ))
                fig.add_trace(go.Scatter(
                    x=turbine_data['date'],
                    y=turbine_data['generator_phase3_temp'],
                    mode='lines',
                    name=f'{turbine} P3',
                    line=dict(color=colors['phase3'], dash='solid' if turbine == 'KR01' else 'dash')
                ))
        else:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=daily_agg['date'],
                y=daily_agg['generator_phase1_temp'],
                mode='lines',
                name='Phase 1',
                line=dict(color='red')
            ))
            fig.add_trace(go.Scatter(
                x=daily_agg['date'],
                y=daily_agg['generator_phase2_temp'],
                mode='lines',
                name='Phase 2',
                line=dict(color='green')
            ))
            fig.add_trace(go.Scatter(
                x=daily_agg['date'],
                y=daily_agg['generator_phase3_temp'],
                mode='lines',
                name='Phase 3',
                line=dict(color='blue')
            ))
        
        fig.update_layout(
            title='Generator Temperatures per Phase',
            xaxis_title='Date',
            yaxis_title='Temperature (°C)',
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Generator bearing temperatures
    col3, col4 = st.columns(2)
    
    with col3:
        if 'generator_bearing_temp' in daily_agg.columns:
            if is_all_turbines:
                fig = px.line(
                    daily_agg,
                    x='date',
                    y='generator_bearing_temp',
                    color='turbine_id',
                    title='Generator Bearing Temperature (Daily Avg)',
                    labels={'generator_bearing_temp': 'Temperature (°C)', 'date': 'Date', 'turbine_id': 'Turbine'}
                )
            else:
                fig = px.line(
                    daily_agg,
                    x='date',
                    y='generator_bearing_temp',
                    title='Generator Bearing Temperature (Daily Avg)',
                    labels={'generator_bearing_temp': 'Temperature (°C)', 'date': 'Date'}
                )
                fig.update_layout(showlegend=False)
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        if 'generator_bearing_temp' in daily_agg.columns:
            if is_all_turbines:
                fig = px.histogram(
                    daily_agg,
                    x='generator_bearing_temp',
                    color='turbine_id',
                    nbins=50,
                    title='Bearing Temperature Distribution (Daily Avg)',
                    labels={'generator_bearing_temp': 'Temperature (°C)', 'turbine_id': 'Turbine'},
                    barmode='overlay',
                    opacity=0.7
                )
            else:
                fig = px.histogram(
                    daily_agg,
                    x='generator_bearing_temp',
                    nbins=50,
                    title='Bearing Temperature Distribution (Daily Avg)',
                    labels={'generator_bearing_temp': 'Temperature (°C)'}
                )
                fig.update_layout(showlegend=False)
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)


def _render_grid_section(df, turbine_id=None):
    """Render grid connection metrics with daily aggregation."""
    st.markdown("### Grid Connection Parameters")
    
    # Daily aggregation
    if 'date' not in df.columns and 'timestamp' in df.columns:
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
    
    agg_dict = {}
    if 'grid_frequency' in df.columns:
        agg_dict['grid_frequency'] = 'mean'
    if 'grid_cosphi' in df.columns:
        agg_dict['grid_cosphi'] = 'mean'
    if 'grid_voltage_phase1' in df.columns:
        agg_dict['grid_voltage_phase1'] = 'mean'
    if 'grid_voltage_phase2' in df.columns:
        agg_dict['grid_voltage_phase2'] = 'mean'
    if 'grid_voltage_phase3' in df.columns:
        agg_dict['grid_voltage_phase3'] = 'mean'
    
    daily_agg = df.groupby('date').agg(agg_dict).reset_index()
    daily_agg['date'] = pd.to_datetime(daily_agg['date'])
    
    col1, col2 = st.columns(2)
    
    # Grid frequency
    with col1:
        if 'grid_frequency' in daily_agg.columns:
            fig = px.histogram(
                daily_agg,
                x='grid_frequency',
                nbins=50,
                title='Grid Frequency Distribution (Daily Avg)',
                labels={'grid_frequency': 'Frequency (Hz)'}
            )
            
            # Add reference lines
            fig.add_vline(x=49.5, line_dash="dash", line_color="red", annotation_text="Lower Limit")
            fig.add_vline(x=50.0, line_dash="dash", line_color="green", annotation_text="Nominal")
            fig.add_vline(x=50.5, line_dash="dash", line_color="red", annotation_text="Upper Limit")
            
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    # Power factor
    with col2:
        if 'grid_cosphi' in daily_agg.columns:
            fig = px.line(
                daily_agg,
                x='date',
                y='grid_cosphi',
                title='Power Factor (cos φ) - Daily Avg',
                labels={'grid_cosphi': 'Power Factor', 'date': 'Date'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    # Phase voltages
    if all(col in daily_agg.columns for col in ['grid_voltage_phase1', 'grid_voltage_phase2', 'grid_voltage_phase3']):
        st.markdown("#### Phase Voltages (Daily Averages)")
        
        col3, col4 = st.columns(2)
        
        with col3:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=daily_agg['date'], y=daily_agg['grid_voltage_phase1'], 
                                   mode='lines', name='Phase 1', line=dict(color='red')))
            fig.add_trace(go.Scatter(x=daily_agg['date'], y=daily_agg['grid_voltage_phase2'], 
                                   mode='lines', name='Phase 2', line=dict(color='green')))
            fig.add_trace(go.Scatter(x=daily_agg['date'], y=daily_agg['grid_voltage_phase3'], 
                                   mode='lines', name='Phase 3', line=dict(color='blue')))
            
            fig.update_layout(
                title='3-Phase Voltages',
                xaxis_title='Date',
                yaxis_title='Voltage (V)',
                height=300
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col4:
            # Voltage balance
            voltage_avg = daily_agg[['grid_voltage_phase1', 'grid_voltage_phase2', 'grid_voltage_phase3']].mean()
            
            fig = go.Figure(data=[
                go.Bar(name='Average Voltage', x=['Phase 1', 'Phase 2', 'Phase 3'], y=voltage_avg.values)
            ])
            
            fig.update_layout(
                title='Phase Voltage Balance',
                yaxis_title='Voltage (V)',
                height=300,
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)


def _render_temperature_section(df, turbine_id=None):
    """Render temperature metrics with daily aggregation."""
    st.markdown("### Temperature Monitoring")
    
    # Daily aggregation
    if 'date' not in df.columns and 'timestamp' in df.columns:
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
    
    agg_dict = {}
    if 'temperature' in df.columns:
        agg_dict['temperature'] = 'mean'
    if 'power_kw' in df.columns:
        agg_dict['power_kw'] = 'mean'
    
    daily_agg = df.groupby('date').agg(agg_dict).reset_index()
    daily_agg['date'] = pd.to_datetime(daily_agg['date'])
    
    col1, col2 = st.columns(2)
    
    # Ambient temperature
    with col1:
        if 'temperature' in daily_agg.columns:
            fig = px.line(
                daily_agg,
                x='date',
                y='temperature',
                title='Daily Average Ambient Temperature',
                labels={'temperature': 'Temperature (°C)', 'date': 'Date'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    # Temperature distribution
    with col2:
        if 'temperature' in daily_agg.columns:
            fig = px.histogram(
                daily_agg,
                x='temperature',
                nbins=50,
                title='Ambient Temperature Distribution (Daily Avg)',
                labels={'temperature': 'Temperature (°C)'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    # Power vs Temperature
    if 'temperature' in daily_agg.columns and 'power_kw' in daily_agg.columns:
        st.markdown("#### Temperature Impact on Performance")
        
        fig = px.scatter(
            daily_agg,
            x='temperature',
            y='power_kw',
            title='Power Output vs Ambient Temperature (Daily Avg)',
            labels={'temperature': 'Temperature (°C)', 'power_kw': 'Power (kW)'},
            opacity=0.6
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)