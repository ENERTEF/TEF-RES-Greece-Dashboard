import streamlit as st

def render_data_table_tab(filtered_df):
    """Render a data table view with fixed sample size and no downloads."""
    st.subheader("Data Table Preview")
    
    # Fixed sample size
    SAMPLE_SIZE = 20
    
    # Security notice
    st.warning(f"""
    **Data Preview Only**  
    This view displays a sample of {SAMPLE_SIZE} records from {len(filtered_df):,} records.  
    Full dataset access is restricted for security purposes.
    """)
    
    # Get display columns
    exclude_cols = ['day_of_week', 'day_name', 'day_of_year', 'week_of_year', 'quarter']
    available_cols = [col for col in filtered_df.columns if col not in exclude_cols]
    
    # Get random records
    sort_col = 'date' if 'date' in available_cols else available_cols[0]
    display_df = filtered_df[available_cols].sample(n=min(SAMPLE_SIZE, len(filtered_df)), random_state=42)
    display_df = display_df.sort_values(by=sort_col)
    
    # Display info
    st.markdown(f"**Showing:** {len(display_df)} (random sampled) of {len(filtered_df):,} records")
    
    # Display table
    st.dataframe(
        display_df,
        width='stretch',
        height=450,
        hide_index=True
    )
    
    # Summary statistics (whole dataset)
    st.markdown("---")
    st.markdown("### Summary Statistics")
    
    numeric_cols = display_df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    exclude_summary_cols = ['day', 'month', 'year']
    summary_cols = [col for col in numeric_cols if col not in exclude_summary_cols]
    
    if len(summary_cols) > 0:
        summary_df = filtered_df[summary_cols].describe().T
        summary_df = summary_df.round(2)
        st.dataframe(summary_df, width='stretch')
        
        st.caption(f"Note: Statistics shown are for the total {len(filtered_df)} records in the selected date range.")
    
    # Info about full dataset
    with st.expander("Full Dataset Information"):
        st.markdown(f"""
        - **Total Records:** {len(filtered_df):,}
        - **Sample Size:** {SAMPLE_SIZE} ({SAMPLE_SIZE/len(filtered_df)*100:.1f}%)
        - **Date Range:** {filtered_df['date'].min().strftime('%Y-%m-%d')} to {filtered_df['date'].max().strftime('%Y-%m-%d')}
        - **Available Columns:** {len(available_cols)}
        """)
