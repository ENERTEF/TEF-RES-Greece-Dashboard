import streamlit as st
import pandas as pd

def render_data_table_tab(filtered_df, turbine_id=None):
    """Render a data table view with fixed sample size (HPP-style)."""
    
    if turbine_id:
        st.subheader(f"Turbine {turbine_id} - Data Table Preview")
    else:
        st.subheader("Wind Farm - Data Table Preview")
    
    # Fixed sample size
    SAMPLE_SIZE = 20
    
    # Security notice
    st.warning(f"""
    **Data Preview Only**  
    This view displays a sample of {SAMPLE_SIZE} records from {len(filtered_df):,} total records.  
    Full dataset access is restricted for security purposes.
    """)
    
    # Get display columns
    exclude_cols = ['day_of_week', 'day_name', 'day_of_year', 'week_of_year', 'quarter', 'source_file', 'source_sheet']
    available_cols = [col for col in filtered_df.columns if col not in exclude_cols]
    
    # Get random sample
    sort_col = 'timestamp' if 'timestamp' in available_cols else available_cols[0]
    display_df = filtered_df[available_cols].sample(n=min(SAMPLE_SIZE, len(filtered_df)), random_state=42)
    display_df = display_df.sort_values(by=sort_col)
    
    # Display info
    st.markdown(f"**Showing:** {len(display_df)} (random sampled) of {len(filtered_df):,} records")
    
    # Display table
    st.dataframe(
        display_df,
        use_container_width=True,
        height=450,
        hide_index=True
    )
    
    # Summary statistics
    st.markdown("---")
    st.markdown("### Summary Statistics")
    
    numeric_cols = filtered_df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    exclude_summary_cols = ['day', 'month', 'year', 'hour', 'day_of_week']
    summary_cols = [col for col in numeric_cols if col not in exclude_summary_cols]
    
    if len(summary_cols) > 0:
        summary_df = filtered_df[summary_cols].describe().T
        summary_df = summary_df.round(2)
        st.dataframe(summary_df, use_container_width=True)
        
        st.caption(f"Note: Statistics shown are for all {len(filtered_df):,} records in the selected date range.")
    
    # Column descriptions
    with st.expander("Column Descriptions"):
        col_descriptions = {
            'energy_kwh': 'Hourly energy production (kWh)',
            'power_kw': 'Instantaneous power output (kW)',
            'active_power': 'Cumulative energy (Wh) - always increasing',
            'wind_speed': 'Wind speed (m/s)',
            'wind_direction': 'Wind direction (degrees)',
            'temperature': 'Ambient temperature (°C)',
            'pitch_angle': 'Blade pitch angle (degrees)',
            'rotor_rpm': 'Rotor speed (RPM)',
            'generator_rpm': 'Generator speed (RPM)',
            'grid_frequency': 'Grid frequency (Hz)',
            'grid_cosphi': 'Power factor (cos φ)',
        }
        
        desc_data = []
        for col in available_cols:
            if col in col_descriptions:
                desc_data.append({'Column': col, 'Description': col_descriptions[col]})
        
        if desc_data:
            desc_df = pd.DataFrame(desc_data)
            st.dataframe(desc_df, use_container_width=True, hide_index=True)
    
    # Dataset info
    with st.expander("Full Dataset Information"):
        date_col = 'date' if 'date' in filtered_df.columns else 'timestamp'
        
        info_text = f"""
        - **Total Records:** {len(filtered_df):,}
        - **Sample Size:** {SAMPLE_SIZE} ({SAMPLE_SIZE/len(filtered_df)*100:.1f}%)
        - **Available Columns:** {len(available_cols)}
        """
        
        if date_col in filtered_df.columns:
            if date_col == 'date':
                info_text += f"\n- **Date Range:** {filtered_df[date_col].min()} to {filtered_df[date_col].max()}"
        
        if 'turbine_id' in filtered_df.columns:
            turbines = filtered_df['turbine_id'].nunique()
            info_text += f"\n- **Turbines:** {turbines}"
        
        st.markdown(info_text)