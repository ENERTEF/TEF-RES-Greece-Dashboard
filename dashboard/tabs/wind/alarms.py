import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

def render_alarms_tab(alarm_df, turbine_id=None):
    """Render alarms and events analysis tab."""
    
    if turbine_id:
        st.subheader(f"Turbine {turbine_id} - Alarms & Events")
    else:
        st.subheader("Wind Farm - Alarms & Events")
    
    if alarm_df is None or alarm_df.empty:
        st.info("No alarm data available for the selected period.")
        return
    
    # Key alarm metrics
    _render_alarm_metrics(alarm_df, turbine_id)
    
    # Turbine comparison charts (only for all turbines view)
    if turbine_id is None and 'turbine_id' in alarm_df.columns and alarm_df['turbine_id'].nunique() > 1:
        st.markdown("---")
        st.markdown("### Turbine Comparison")
        _render_turbine_comparison(alarm_df)
    
    st.markdown("---")
    
    # Alarm analysis sections
    col1, col2 = st.columns(2)
    
    with col1:
        _render_alarm_frequency(alarm_df)
    
    with col2:
        _render_alarm_categories(alarm_df)
    
    # Downtime analysis
    st.markdown("---")
    st.markdown("### Downtime Analysis")
    
    col3, col4 = st.columns(2)
    
    with col3:
        _render_downtime_chart(alarm_df)
    
    with col4:
        _render_energy_loss(alarm_df)
    
    # Alarm timeline
    st.markdown("---")
    _render_alarm_timeline(alarm_df, turbine_id)
    
    # Alarm details table
    st.markdown("---")
    _render_alarm_table(alarm_df)


def _render_alarm_metrics(alarm_df, turbine_id):
    """Render key alarm metrics."""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_alarms = len(alarm_df)
        st.metric("Total Alarms", f"{total_alarms}")
    
    with col2:
        if 'duration_hours' in alarm_df.columns:
            total_downtime = alarm_df['duration_hours'].sum()
            st.metric("Total Downtime", f"{total_downtime:.1f} hrs")
        else:
            st.metric("Total Downtime", "N/A")
    
    with col3:
        if 'duration_hours' in alarm_df.columns:
            avg_duration = alarm_df['duration_hours'].mean()
            st.metric("Avg Duration", f"{avg_duration:.1f} hrs")
        else:
            st.metric("Avg Duration", "N/A")
    
    with col4:
        if 'lost_kwh' in alarm_df.columns:
            total_loss = alarm_df['lost_kwh'].sum() / 1000  # Convert to MWh
            st.metric("Energy Loss", f"{total_loss:.1f} MWh")
        else:
            st.metric("Energy Loss", "N/A")


def _render_turbine_comparison(alarm_df):
    """Render turbine comparison charts for all turbines view."""
    
    # Count alarms per turbine
    alarm_counts = alarm_df.groupby('turbine_id').size().reset_index(name='alarm_count')
    
    # Get downtime per turbine
    if 'duration_hours' in alarm_df.columns:
        downtime = alarm_df.groupby('turbine_id')['duration_hours'].sum().reset_index(name='total_downtime')
        alarm_counts = alarm_counts.merge(downtime, on='turbine_id', how='left')
    
    # Get energy loss per turbine
    if 'lost_kwh' in alarm_df.columns:
        loss = alarm_df.groupby('turbine_id')['lost_kwh'].sum().reset_index(name='total_loss')
        alarm_counts = alarm_counts.merge(loss, on='turbine_id', how='left')
    
    turbine_stats = alarm_counts
    
    # Create three columns for the charts
    col1, col2, col3 = st.columns(3)
    
    # Chart 1: Alarm Count
    with col1:
        fig = px.pie(
            turbine_stats,
            values='alarm_count',
            names='turbine_id',
            title='Alarm Count by Turbine',
            hole=0.4
        )
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    # Chart 2: Total Downtime
    with col2:
        if 'total_downtime' in turbine_stats.columns:
            fig = px.bar(
                turbine_stats,
                x='turbine_id',
                y='total_downtime',
                title='Total Downtime by Turbine',
                labels={'total_downtime': 'Downtime (hours)', 'turbine_id': 'Turbine'},
                color='total_downtime',
                color_continuous_scale='Reds'
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Downtime data not available")
    
    # Chart 3: Total Energy Loss
    with col3:
        if 'total_loss' in turbine_stats.columns:
            turbine_stats['lost_mwh'] = turbine_stats['total_loss'] / 1000
            
            fig = px.bar(
                turbine_stats,
                x='turbine_id',
                y='lost_mwh',
                title='Total Energy Loss by Turbine',
                labels={'lost_mwh': 'Energy Loss (MWh)', 'turbine_id': 'Turbine'},
                color='lost_mwh',
                color_continuous_scale='Oranges'
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Energy loss data not available")


def _render_alarm_frequency(alarm_df):
    """Render alarm frequency over time."""
    st.markdown("#### Alarm Frequency")
    
    if 'timestamp_start' in alarm_df.columns:
        alarm_df['date'] = pd.to_datetime(alarm_df['timestamp_start']).dt.date
        
        daily_alarms = alarm_df.groupby('date').size().reset_index(name='count')
        
        fig = px.bar(
            daily_alarms,
            x='date',
            y='count',
            title='Daily Alarm Count',
            labels={'count': 'Number of Alarms', 'date': 'Date'}
        )
        fig.update_layout(height=300, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Timestamp information not available")


def _render_alarm_categories(alarm_df):
    """Render alarm distribution by category."""
    st.markdown("#### Alarm Categories")
    
    # Try different possible column names for alarm type/category
    category_col = None
    for col in ['alarm_type', 'category', 'alarm_category', 'type', 'alarm_name']:
        if col in alarm_df.columns:
            category_col = col
            break
    
    if category_col:
        category_counts = alarm_df[category_col].value_counts().head(10)
        
        fig = px.bar(
            x=category_counts.values,
            y=category_counts.index,
            orientation='h',
            title='Top 10 Alarm Types',
            labels={'x': 'Count', 'y': 'Alarm Type'}
        )
        fig.update_layout(height=300, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Alarm category information not available")


def _render_downtime_chart(alarm_df):
    """Render downtime analysis chart with proper range."""
    st.markdown("#### Downtime Distribution")
    
    if 'duration_hours' in alarm_df.columns:
        # Filter: duration >= 0 and cap at 720 hours (1 month)
        downtime_df = alarm_df[alarm_df['duration_hours'] >= 0].copy()
        
        if len(downtime_df) > 0:
            # Cap durations at 720 hours for visualization
            MAX_DURATION = 720  # 1 month
            downtime_df['duration_capped'] = downtime_df['duration_hours'].clip(upper=MAX_DURATION)
            
            # Count how many are capped
            capped_count = (downtime_df['duration_hours'] > MAX_DURATION).sum()
            
            fig = px.histogram(
                downtime_df,
                x='duration_capped',
                nbins=30,
                title='Event Duration Distribution',
                labels={'duration_capped': 'Duration (hours)'}
            )
            
            # Set x-axis range from 0 to 720
            fig.update_xaxes(range=[0, MAX_DURATION])
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
            
            if capped_count > 0:
                st.caption(f"- {capped_count} event(s) exceeded 720 hours (shown at max)")
        else:
            st.info("No downtime events")
    else:
        st.info("Duration information not available")


def _render_energy_loss(alarm_df):
    """Render energy loss analysis."""
    st.markdown("#### Energy Loss by Event")
    
    if 'lost_kwh' in alarm_df.columns:
        # Get top events by energy loss
        top_losses = alarm_df.nlargest(10, 'lost_kwh').copy()
        top_losses['lost_mwh'] = top_losses['lost_kwh'] / 1000
        
        if 'timestamp_start' in top_losses.columns:
            top_losses['date'] = pd.to_datetime(top_losses['timestamp_start']).dt.strftime('%Y-%m-%d')
            
            fig = px.bar(
                top_losses,
                x='lost_mwh',
                y='date',
                orientation='h',
                title='Top 10 Events by Energy Loss',
                labels={'lost_mwh': 'Energy Loss (MWh)', 'date': 'Date'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            fig = px.bar(
                x=top_losses['lost_mwh'],
                y=range(len(top_losses)),
                orientation='h',
                title='Top 10 Events by Energy Loss',
                labels={'x': 'Energy Loss (MWh)', 'y': 'Event #'}
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Energy loss information not available")


def _render_alarm_timeline(alarm_df, turbine_id):
    """Render alarm timeline - per turbine if viewing all turbines."""
    st.markdown("### Alarm Timeline")
    
    if 'timestamp_start' not in alarm_df.columns or 'timestamp_end' not in alarm_df.columns:
        st.info("Timeline data not available")
        return
    
    # Check if we're viewing all turbines
    is_all_turbines = turbine_id is None and 'turbine_id' in alarm_df.columns and alarm_df['turbine_id'].nunique() > 1
    
    if is_all_turbines:
        # Show separate timeline for each turbine
        turbines = sorted(alarm_df['turbine_id'].unique())
        
        # Sample alarms per turbine to avoid overcrowding
        plot_data = []
        for t_id in turbines:
            turbine_alarms = alarm_df[alarm_df['turbine_id'] == t_id]
            
            # Take top 50 by duration for each turbine
            if len(turbine_alarms) > 50:
                sampled = turbine_alarms.nlargest(50, 'duration_hours')
            else:
                sampled = turbine_alarms
            
            plot_data.append(sampled)
        
        plot_df = pd.concat(plot_data, ignore_index=True)
        
        # Create subplot figure with one row per turbine
        fig = go.Figure()
        
        # Y-axis positions for each turbine
        y_positions = {t_id: idx for idx, t_id in enumerate(turbines)}
        
        # Track which duration categories we've added to legend
        legend_added = {'short': False, 'medium': False, 'long': False}
        
        for idx, row in plot_df.iterrows():
            # Get turbine y-position
            y_pos = y_positions[row['turbine_id']]
            
            # Determine color and category by duration
            if 'duration_hours' in row and pd.notna(row['duration_hours']):
                if row['duration_hours'] < 1:
                    color = 'rgb(255, 255, 0)'  # Yellow
                    category = 'short'
                    duration_label = '<1hr'
                elif row['duration_hours'] < 6:
                    color = 'rgb(255, 165, 0)'  # Orange
                    category = 'medium'
                    duration_label = '1-6hrs'
                else:
                    color = 'rgb(255, 0, 0)'  # Red
                    category = 'long'
                    duration_label = '>6hrs'
            else:
                color = 'rgb(128, 128, 128)'  # Gray
                category = 'unknown'
                duration_label = 'Unknown'
            
            # Get label
            label = f"{row['turbine_id']}<br>Duration: {row.get('duration_hours', 'N/A'):.1f}h"
            if 'alarm_type' in row and pd.notna(row['alarm_type']):
                label = f"{row['turbine_id']}: {row['alarm_type']}<br>Duration: {row.get('duration_hours', 'N/A'):.1f}h"
            
            # Add to legend only once per category
            show_legend = not legend_added.get(category, False)
            if show_legend and category != 'unknown':
                legend_added[category] = True
                legend_name = duration_label
            else:
                legend_name = None
            
            fig.add_trace(go.Scatter(
                x=[row['timestamp_start'], row['timestamp_end']],
                y=[y_pos, y_pos],
                mode='lines+markers',
                name=legend_name,
                legendgroup=category,
                line=dict(color=color, width=8),
                marker=dict(size=8, color=color),
                hovertemplate=label + '<extra></extra>',
                showlegend=show_legend if category != 'unknown' else False
            ))
        
        fig.update_layout(
            title=f'Alarm Events Timeline by Turbine (Top 50 per turbine)',
            xaxis_title='Time',
            yaxis=dict(
                tickmode='array',
                tickvals=list(y_positions.values()),
                ticktext=list(y_positions.keys()),
                title='Turbine'
            ),
            height=max(300, len(turbines) * 80),
            legend=dict(
                title="Duration",
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
    else:
        # Single turbine view - original behavior
        plot_df = alarm_df if len(alarm_df) < 100 else alarm_df.nlargest(100, 'duration_hours')
        
        fig = go.Figure()
        
        # Track which duration categories we've added to legend
        legend_added = {'short': False, 'medium': False, 'long': False}
        
        for idx, row in plot_df.iterrows():
            # Determine color and category by duration
            if 'duration_hours' in row and pd.notna(row['duration_hours']):
                if row['duration_hours'] < 1:
                    color = 'rgb(255, 255, 0)'  # Yellow
                    category = 'short'
                    duration_label = '<1hr'
                elif row['duration_hours'] < 6:
                    color = 'rgb(255, 165, 0)'  # Orange
                    category = 'medium'
                    duration_label = '1-6hrs'
                else:
                    color = 'rgb(255, 0, 0)'  # Red
                    category = 'long'
                    duration_label = '>6hrs'
            else:
                color = 'rgb(128, 128, 128)'  # Gray
                category = 'unknown'
                duration_label = 'Unknown'
            
            # Get label
            label = f"Duration: {row.get('duration_hours', 'N/A'):.1f}h"
            if 'alarm_type' in row and pd.notna(row['alarm_type']):
                label = f"{row['alarm_type']}<br>{label}"
            
            # Add to legend only once per category
            show_legend = not legend_added.get(category, False)
            if show_legend and category != 'unknown':
                legend_added[category] = True
                legend_name = duration_label
            else:
                legend_name = None
            
            fig.add_trace(go.Scatter(
                x=[row['timestamp_start'], row['timestamp_end']],
                y=[0, 0],
                mode='lines+markers',
                name=legend_name,
                legendgroup=category,
                line=dict(color=color, width=8),
                marker=dict(size=8, color=color),
                hovertemplate=label + '<extra></extra>',
                showlegend=show_legend if category != 'unknown' else False
            ))
        
        fig.update_layout(
            title=f'Alarm Events Timeline (Showing {"all" if len(alarm_df) < 100 else "top 100"})',
            xaxis_title='Time',
            yaxis=dict(visible=False),
            height=200,
            legend=dict(
                title="Duration",
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)


def _render_alarm_table(alarm_df):
    """Render alarm details table with random sampling."""
    st.markdown("### Alarm Details")
    
    # Select columns to display
    display_cols = []
    
    for col in ['timestamp_start', 'timestamp_end', 'turbine_id', 'alarm_type', 
                'category', 'duration_hours', 'lost_kwh', 'description']:
        if col in alarm_df.columns:
            display_cols.append(col)
    
    if display_cols:
        # Random sample of 20 alarms
        if len(alarm_df) > 20:
            display_df = alarm_df[display_cols].sample(n=20, random_state=42)
        else:
            display_df = alarm_df[display_cols]
        
        # Sort by start time if available
        if 'timestamp_start' in display_df.columns:
            display_df = display_df.sort_values('timestamp_start', ascending=False)
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )
        
        st.caption(f"Showing random sample of 20 from {len(alarm_df)} total alarms")
    else:
        st.info("Alarm detail columns not available")
    
    # Statistics by turbine (if viewing all turbines)
    if 'turbine_id' in alarm_df.columns and alarm_df['turbine_id'].nunique() > 1:
        with st.expander("Detailed Statistics by Turbine"):
            # Build aggregation dictionary dynamically
            agg_dict = {}
            
            if 'timestamp_start' in alarm_df.columns:
                agg_dict['timestamp_start'] = 'count'
            elif 'alarm_type' in alarm_df.columns:
                agg_dict['alarm_type'] = 'count'
            else:
                count_col = [c for c in alarm_df.columns if c != 'turbine_id'][0]
                agg_dict[count_col] = 'count'
            
            if 'duration_hours' in alarm_df.columns:
                agg_dict['duration_hours'] = ['sum', 'mean', 'max']
            
            if 'lost_kwh' in alarm_df.columns:
                agg_dict['lost_kwh'] = 'sum'
            
            turbine_stats = alarm_df.groupby('turbine_id').agg(agg_dict).reset_index()
            
            # Flatten column names
            turbine_stats.columns = ['_'.join(col).strip('_') if isinstance(col, tuple) else col 
                                    for col in turbine_stats.columns.values]
            
            # Rename for clarity
            rename_dict = {}
            for col in turbine_stats.columns:
                if 'timestamp_start_count' in col or 'alarm_type_count' in col:
                    rename_dict[col] = 'Alarm Count'
                elif 'duration_hours_sum' in col:
                    rename_dict[col] = 'Total Downtime (hrs)'
                elif 'duration_hours_mean' in col:
                    rename_dict[col] = 'Avg Downtime (hrs)'
                elif 'duration_hours_max' in col:
                    rename_dict[col] = 'Max Downtime (hrs)'
                elif 'lost_kwh_sum' in col:
                    rename_dict[col] = 'Total Loss (kWh)'
                elif col == 'turbine_id':
                    rename_dict[col] = 'Turbine'
            
            turbine_stats = turbine_stats.rename(columns=rename_dict)
            
            st.dataframe(turbine_stats, use_container_width=True, hide_index=True)