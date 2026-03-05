import streamlit as st
import pandas as pd

def apply_sidebar_filters(df, res_source):
    """
    Apply sidebar filters for RES data (HPP, Wind, Solar, etc.) and return filtered dataframe.
    
    This function provides a unified date filtering interface that works with both:
    - HPP data (with 'date' column)
    - Wind/Solar data (with 'date' or 'timestamp' column)
    
    Parameters:
    -----------
    df : pd.DataFrame
        The full dataframe to filter
    res_source : str
        Name of the RES source (e.g., 'asomata', 'wind', 'KR01')
    
    Returns:
    --------
    pd.DataFrame
        Filtered dataframe based on selected date range
    """
    st.sidebar.markdown("---")
    st.sidebar.header("Data Filters")
    
    # Determine which date column to use
    if 'date' in df.columns:
        date_col = 'date'
        has_timestamp = False
    elif 'timestamp' in df.columns:
        date_col = 'timestamp'
        has_timestamp = True
        # Ensure timestamp is datetime
        if df[date_col].dtype != 'datetime64[ns]':
            df[date_col] = pd.to_datetime(df[date_col])
    else:
        st.sidebar.error("No date or timestamp column found in data")
        return df
    
    # Get date range from data
    if has_timestamp:
        min_date = df[date_col].min()
        max_date = df[date_col].max()
        # Convert to date for display
        min_date_display = min_date.date() if hasattr(min_date, 'date') else min_date
        max_date_display = max_date.date() if hasattr(max_date, 'date') else max_date
    else:
        min_date = df[date_col].min()
        max_date = df[date_col].max()
        min_date_display = min_date
        max_date_display = max_date
    
    # Extract year and month for filtering (if not already present)
    if 'year_month' not in df.columns:
        if has_timestamp:
            df['year_month'] = df[date_col].dt.to_period('M')
        else:
            df['year_month'] = df[date_col].dt.to_period('M')
    
    # Extract year if not already present
    if 'year' not in df.columns:
        if has_timestamp:
            df['year'] = df[date_col].dt.year
        else:
            df['year'] = df[date_col].dt.year
    
    st.sidebar.markdown("### Date Range Filter")
    
    # Create two columns for start and end date
    col1, col2 = st.sidebar.columns(2)
    
    with col1:
        start_date = st.date_input(
            "Start Date",
            value=min_date_display,
            min_value=min_date_display,
            max_value=max_date_display,
            key=f'{res_source}_start_date',
            help="Select the starting date"
        )
    
    with col2:
        end_date = st.date_input(
            "End Date",
            value=max_date_display,
            min_value=min_date_display,
            max_value=max_date_display,
            key=f'{res_source}_end_date',
            help="Select the ending date"
        )
    
    # Ensure start_date is before end_date
    if start_date > end_date:
        st.sidebar.error("⚠️ Start date must be before end date!")
        st.stop()
    
    # Convert dates to pandas Timestamp for comparison
    start_date_ts = pd.Timestamp(start_date)
    end_date_ts = pd.Timestamp(end_date)
    
    # Filter data by date range
    if has_timestamp:
        # For timestamp columns, compare directly
        filtered_df = df[
            (df[date_col] >= start_date_ts) & 
            (df[date_col] <= end_date_ts)
        ].copy()
    else:
        # For date columns, use the same comparison
        filtered_df = df[
            (df[date_col] >= start_date_ts) & 
            (df[date_col] <= end_date_ts)
        ].copy()
    
    # Display filter info
    st.sidebar.markdown("---")
    
    # Format dates for display
    if has_timestamp:
        full_start = min_date.strftime('%Y-%m-%d') if hasattr(min_date, 'strftime') else str(min_date)
        full_end = max_date.strftime('%Y-%m-%d') if hasattr(max_date, 'strftime') else str(max_date)
    else:
        full_start = min_date.strftime('%Y-%m-%d')
        full_end = max_date.strftime('%Y-%m-%d')
    
    filtered_start = start_date.strftime('%Y-%m-%d')
    filtered_end = end_date.strftime('%Y-%m-%d')
    
    # Calculate percentage
    pct = (len(filtered_df)/len(df)*100) if len(df) > 0 else 0
    
    # Get unique years and months in filtered data
    n_years = len(filtered_df['year'].unique()) if 'year' in filtered_df.columns else 'N/A'
    n_months = len(filtered_df['year_month'].unique()) if 'year_month' in filtered_df.columns else 'N/A'
    
    st.sidebar.info(f"""
    **Data Range**  
    📅 Full: {full_start} to {full_end}
    
    **Filtered Range**  
    📅 {filtered_start} to {filtered_end}
    
    **Records**  
    Total: {len(df):,} records  
    Filtered: {len(filtered_df):,} records ({pct:.1f}%)
    
    **Years in Filter:** {n_years}  
    **Months in Filter:** {n_months}
    """)
    
    # Clean up temporary columns if they weren't there before
    if 'year_month' not in df.columns and 'year_month' in filtered_df.columns:
        filtered_df = filtered_df.drop('year_month', axis=1)
    if 'year' not in df.columns and 'year' in filtered_df.columns:
        filtered_df = filtered_df.drop('year', axis=1)
    
    return filtered_df


# Backward compatibility alias for wind-specific filters
def apply_wind_sidebar_filters(df, turbine_id=None):
    """
    Apply sidebar filters to wind data.
    
    This is a backward compatibility wrapper that calls the unified apply_sidebar_filters.
    
    Parameters:
    -----------
    df : pd.DataFrame
        Wind data to filter
    turbine_id : str, optional
        Turbine ID for unique session keys
    
    Returns:
    --------
    pd.DataFrame
        Filtered dataframe
    """
    # Use turbine_id as res_source if provided, otherwise use 'wind'
    res_source = f'wind_{turbine_id}' if turbine_id else 'wind'
    return apply_sidebar_filters(df, res_source)


def apply_pv_sidebar_filters(df, inverter_id=None):
    """
    Apply sidebar filters to PV data using the unified apply_sidebar_filters.

    Parameters:
    -----------
    df : pd.DataFrame
        PV dataframe with a 'date' column
    inverter_id : str, optional
        Inverter ID for unique session keys

    Returns:
    --------
    pd.DataFrame
        Filtered dataframe
    """
    res_source = f'pv_{inverter_id}' if inverter_id else 'pv'
    return apply_sidebar_filters(df, res_source)


def filter_optional_pv_df(df, res_source, start_date, end_date, date_col="date"):
    """
    Helper to filter optional PV dfs (site/sensors/soiling/strings) to the SAME date range
    selected for the inverter df.

    This is useful because apply_sidebar_filters() currently *creates* the date inputs.
    Here we just apply the chosen range to other dfs without creating extra widgets.

    Parameters:
    -----------
    df : pd.DataFrame | None
    res_source : str
        only used for consistent error messages if needed
    start_date : datetime/date-like
    end_date : datetime/date-like
    date_col : str

    Returns:
    --------
    pd.DataFrame | None
    """
    if df is None or df.empty:
        return df

    if date_col not in df.columns:
        # Keep silent-ish: optional dataset may not have date
        return df

    try:
        if df[date_col].dtype != 'datetime64[ns]':
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

        start_ts = pd.Timestamp(start_date)
        end_ts = pd.Timestamp(end_date)

        return df[(df[date_col] >= start_ts) & (df[date_col] <= end_ts)].copy()

    except Exception as e:
        st.warning(f"Could not filter optional PV data ({res_source}): {e}")
        return df
