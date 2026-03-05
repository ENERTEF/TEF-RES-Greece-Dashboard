"""
Data Table Tab - Display sample data and statistics
"""

import streamlit as st
import pandas as pd


def render_data_table_tab(filtered_df, title="Data"):
    """Render data table with sample and statistics."""
    
    st.markdown(f"### {title} - Data Preview")
    
    if filtered_df.empty:
        st.info("No data available")
        return
    
    # Summary statistics
    st.markdown("#### Summary Statistics")
    
    numeric_cols = filtered_df.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        stats = filtered_df[numeric_cols].describe().T
        stats['count'] = stats['count'].astype(int)
        
        # Format numbers
        for col in ['mean', 'std', 'min', '25%', '50%', '75%', 'max']:
            if col in stats.columns:
                stats[col] = stats[col].round(2)
        
        st.dataframe(stats, use_container_width=True)
    
    # Sample data
    st.markdown("#### Sample Data (20 random records)")
    
    # Show random sample to protect full dataset
    sample_size = min(20, len(filtered_df))
    sample_df = filtered_df.sample(n=sample_size, random_state=42)
    
    # Sort by date for display
    if 'date' in sample_df.columns:
        sample_df = sample_df.sort_values('date')
    
    st.dataframe(sample_df, use_container_width=True, hide_index=True)
    
    # Data info
    st.markdown("#### Data Information")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Records", len(filtered_df))
    
    with col2:
        st.metric("Columns", len(filtered_df.columns))
    
    with col3:
        if 'date' in filtered_df.columns:
            date_range = (filtered_df['date'].max() - filtered_df['date'].min()).days
            st.metric("Date Range (days)", date_range)
    
    # Column descriptions
    with st.expander("Column Descriptions"):
        col_info = []
        for col in filtered_df.columns:
            dtype = str(filtered_df[col].dtype)
            non_null = filtered_df[col].notna().sum()
            null_pct = (filtered_df[col].isna().sum() / len(filtered_df) * 100)
            
            col_info.append({
                'Column': col,
                'Type': dtype,
                'Non-Null': non_null,
                'Null %': f"{null_pct:.1f}%"
            })
        
        col_df = pd.DataFrame(col_info)
        st.dataframe(col_df, use_container_width=True, hide_index=True)