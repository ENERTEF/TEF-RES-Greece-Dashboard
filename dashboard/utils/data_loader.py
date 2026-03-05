import os
import re
import glob
import pandas as pd
import streamlit as st
from config import WIND_PREPROCESSING_CONFIG, PV_PREPROCESSING_CONFIG

@st.cache_data
def load_data(data_file):
    """Load and cache the consolidated data."""
    try:
        df = pd.read_csv(data_file)
        df['date'] = pd.to_datetime(df['date'])
        return df
    except FileNotFoundError:
        st.error(f"Data file not found. Please ensure '{data_file}' exists.")
        return None

@st.cache_data(ttl=3600)
def load_wind_data(base_path):
    """Load wind farm data."""
    try:
        # Load SCADA data
        scada_path = os.path.join(base_path, 'wind_farm_consolidated.csv')
        scada_df = pd.read_csv(scada_path)
        
        # Convert timestamp
        if 'timestamp' in scada_df.columns:
            scada_df['timestamp'] = pd.to_datetime(scada_df['timestamp'])
        
        if 'date' in scada_df.columns:
            scada_df['date'] = pd.to_datetime(scada_df['date'])
        
        # Load alarm data (optional)
        try:
            alarm_path = os.path.join(base_path, 'wind_farm_alarms.csv')
            alarm_df = pd.read_csv(alarm_path) if alarm_path else None
            
            if alarm_df is not None and 'timestamp_start' in alarm_df.columns:
                alarm_df['timestamp_start'] = pd.to_datetime(alarm_df['timestamp_start'])
                alarm_df['timestamp_end'] = pd.to_datetime(alarm_df['timestamp_end'])
        except:
            alarm_df = None
        
        # Load daily data (optional)
        try:
            daily_path = os.path.join(base_path, 'wind_farm_daily.csv')
            daily_df = pd.read_csv(daily_path) if daily_path else None
            
            if daily_df is not None and 'date' in daily_df.columns:
                daily_df['date'] = pd.to_datetime(daily_df['date'])
        except:
            daily_df = None
        
        # Load turbine summary (optional)
        try:
            summary_path = os.path.join(WIND_PREPROCESSING_CONFIG['report_dir'], 'wind_farm_turbine_summary.csv')
            turbine_summary = pd.read_csv(summary_path) if summary_path else None
        except:
            turbine_summary = None
        
        return scada_df, alarm_df, daily_df, turbine_summary
        
    except Exception as e:
        st.error(f"Error loading wind data: {e}")
        return None, None, None, None

@st.cache_data(ttl=3600)
def load_pv_data(base_path):
    """
    Load PV farm data from multiple CSV files.
    
    Returns:
    --------
    tuple: (site_df, sensors_df, inverters_dict, strings_current_df, strings_energy_df, 
            strings_power_df, soiling_df)
    """
    try:
        # Load site-level data
        site_path = os.path.join(base_path, 'site.csv')
        site_df = pd.read_csv(site_path) if os.path.exists(site_path) else None
        if site_df is not None and 'date' in site_df.columns:
            site_df['date'] = pd.to_datetime(site_df['date'])
        
        # Load sensor data
        sensors_path = os.path.join(base_path, 'sensors.csv')
        sensors_df = pd.read_csv(sensors_path) if os.path.exists(sensors_path) else None
        if sensors_df is not None and 'date' in sensors_df.columns:
            sensors_df['date'] = pd.to_datetime(sensors_df['date'])
        
        # Load soiling data
        soiling_path = os.path.join(base_path, 'soiling.csv')
        soiling_df = pd.read_csv(soiling_path) if os.path.exists(soiling_path) else None
        if soiling_df is not None and 'date' in soiling_df.columns:
            soiling_df['date'] = pd.to_datetime(soiling_df['date'])
        
        # Load inverter data (inverter_01.csv through inverter_24.csv)
        inverters_dict = {}
        for i in range(1, 25):
            inv_file = f'inverter_{i:02d}.csv'
            inv_path = os.path.join(base_path, inv_file)
            if os.path.exists(inv_path):
                inv_df = pd.read_csv(inv_path)
                if 'date' in inv_df.columns:
                    inv_df['date'] = pd.to_datetime(inv_df['date'])
                inverters_dict[i] = inv_df
        
        # Load string data
        strings_current_path = os.path.join(base_path, 'strings_dc_current.csv')
        strings_current_df = pd.read_csv(strings_current_path) if os.path.exists(strings_current_path) else None
        if strings_current_df is not None and 'date' in strings_current_df.columns:
            strings_current_df['date'] = pd.to_datetime(strings_current_df['date'])
        
        strings_energy_path = os.path.join(base_path, 'strings_dc_energy.csv')
        strings_energy_df = pd.read_csv(strings_energy_path) if os.path.exists(strings_energy_path) else None
        if strings_energy_df is not None and 'date' in strings_energy_df.columns:
            strings_energy_df['date'] = pd.to_datetime(strings_energy_df['date'])
        
        strings_power_path = os.path.join(base_path, 'strings_dc_power.csv')
        strings_power_df = pd.read_csv(strings_power_path) if os.path.exists(strings_power_path) else None
        if strings_power_df is not None and 'date' in strings_power_df.columns:
            strings_power_df['date'] = pd.to_datetime(strings_power_df['date'])
        
        return (site_df, sensors_df, inverters_dict, strings_current_df, 
                strings_energy_df, strings_power_df, soiling_df)
        
    except Exception as e:
        st.error(f"Error loading PV data: {e}")
        return None, None, {}, None, None, None, None


def get_inverter_data(inverters_dict, inverter_nums):
    """
    Get combined data for specified inverter(s).
    
    Parameters:
    -----------
    inverters_dict : dict
        Dictionary of inverter dataframes
    inverter_nums : list or int
        List of inverter numbers or single inverter number
    
    Returns:
    --------
    pd.DataFrame or None
    """
    if isinstance(inverter_nums, int):
        inverter_nums = [inverter_nums]
    
    dfs = []
    for num in inverter_nums:
        if num in inverters_dict:
            df = inverters_dict[num].copy()
            df['inverter_num'] = num
            dfs.append(df)
    
    if not dfs:
        return None
    
    if len(dfs) == 1:
        return dfs[0]
    
    # Combine multiple inverters
    combined = pd.concat(dfs, ignore_index=True)
    return combined


def aggregate_inverter_metrics(inverters_dict, inverter_nums=None):
    """
    Aggregate key metrics across multiple inverters.
    
    Parameters:
    -----------
    inverters_dict : dict
        Dictionary of inverter dataframes
    inverter_nums : list, optional
        List of inverter numbers to aggregate. If None, uses all inverters.
    
    Returns:
    --------
    pd.DataFrame with aggregated metrics by date
    """
    if inverter_nums is None:
        inverter_nums = list(inverters_dict.keys())
    
    aggregated_data = []
    
    for num in inverter_nums:
        if num in inverters_dict:
            df = inverters_dict[num].copy()
            df['inverter_num'] = num
            aggregated_data.append(df)
    
    if not aggregated_data:
        return None
    
    # Combine all data
    combined = pd.concat(aggregated_data, ignore_index=True)
    
    # Aggregate by date
    agg_dict = {}
    
    # Energy metrics (sum across inverters)
    if 'energy_ac' in combined.columns:
        agg_dict['energy_ac'] = 'sum'
    if 'energy_dc' in combined.columns:
        agg_dict['energy_dc'] = 'sum'
    
    # Power metrics (mean across inverters)
    if 'ac_power' in combined.columns:
        agg_dict['ac_power'] = 'mean'
    if 'dc_power' in combined.columns:
        agg_dict['dc_power'] = 'mean'
    
    # Current and voltage (mean)
    if 'dc_current' in combined.columns:
        agg_dict['dc_current'] = 'mean'
    if 'dc_voltage' in combined.columns:
        agg_dict['dc_voltage'] = 'mean'
    if 'ac_current' in combined.columns:
        agg_dict['ac_current'] = 'mean'
    if 'ac_voltage' in combined.columns:
        agg_dict['ac_voltage'] = 'mean'
    
    # Efficiency and performance (mean)
    if 'efficiency' in combined.columns:
        agg_dict['efficiency'] = 'mean'
    if 'power_factor' in combined.columns:
        agg_dict['power_factor'] = 'mean'
    
    # Temperature (mean)
    if 'temperature' in combined.columns:
        agg_dict['temperature'] = 'mean'
    
    # Frequency (mean)
    if 'frequency' in combined.columns:
        agg_dict['frequency'] = 'mean'
    
    if not agg_dict:
        return combined
    
    aggregated = combined.groupby('date').agg(agg_dict).reset_index()
    
    # Add count of active inverters per date
    aggregated['active_inverters'] = combined.groupby('date')['inverter_num'].nunique().values
    
    return aggregated
