"""Common UI components and styling for the dashboard."""

import streamlit as st
from typing import Optional


def apply_custom_css():
    """Apply custom CSS styling to the dashboard."""
    st.markdown("""
        <style>
        .main { padding: 0rem 1rem; }
        .stMainBlockContainer { padding-top: 2rem; }
        .stMetric {
            background-color: #f0f2f6;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 { color: #1f77b4; padding-bottom: 10px; }
        /* HPP card - Blue gradient */
        .hpp-card {
            background: linear-gradient(135deg, #667eea 0%, #7290ff 100%);
            padding: 20px;
            border-radius: 10px;
            color: white;
            margin-bottom: 20px;
        }

        /* Wind card - Grey gradient */
        .wind-card {
            background: linear-gradient(135deg, #636e72 0%, #8395a7 100%);
            padding: 20px;
            border-radius: 10px;
            color: white;
            margin-bottom: 20px;
        }

        /* PV/Solar card - Orange/Yellow gradient */
        .pv-card {
            background: linear-gradient(135deg, #f39c12 0%, #f1c40f 100%);
            padding: 20px;
            border-radius: 10px;
            color: white;
            margin-bottom: 20px;
        }
        /* Target buttons within the st-key-hpp_selector* keys */
        .st-key-hpp_selector1 button[kind="primary"],
        .st-key-hpp_selector2 button[kind="primary"],
        .st-key-hpp_selector3 button[kind="primary"] {
            background-color: #7290ff !important;
            border-color: #7290ff !important;
        }        
        .st-key-hpp_selector1 button[kind="primary"]:hover,
        .st-key-hpp_selector2 button[kind="primary"]:hover,
        .st-key-hpp_selector3 button[kind="primary"]:hover {
            background-color: #5a75e0 !important;
            border-color: #5a75e0 !important;
        }
        .st-key-hpp_selector1 button[kind="primary"]:focus,
        .st-key-hpp_selector2 button[kind="primary"]:focus,
        .st-key-hpp_selector3 button[kind="primary"]:focus {
            background-color: #7290ff !important;
            border-color: #7290ff !important;
            box-shadow: 0 0 0 0.2rem rgba(114, 144, 255, 0.5) !important;
        }
        .st-key-hpp_selector1 button[kind="secondary"]:hover,
        .st-key-hpp_selector2 button[kind="secondary"]:hover,
        .st-key-hpp_selector3 button[kind="secondary"]:hover {
            background-color: #7290ff !important;
            border-color: #7290ff !important;
            color: white !important;
        }
        .st-key-hpp_selector1 button[kind="secondary"]:focus,
        .st-key-hpp_selector2 button[kind="secondary"]:focus,
        .st-key-hpp_selector3 button[kind="secondary"]:focus {
            border-color: #7290ff !important;
            box-shadow: 0 0 0 0.2rem rgba(114, 144, 255, 0.5) !important;
        }
        /* Enhanced Tab Styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: #f0f2f6;
            padding: 8px;
            border-radius: 8px;
        }        
        .stTabs [data-baseweb="tab"] {
            height: 50px;
            padding: 0 24px;
            background-color: white;
            border-radius: 6px;
            font-weight: 500;
            font-size: 16px;
            border: 2px solid transparent;
            transition: all 0.3s ease;
        }        
        .stTabs [data-baseweb="tab"]:hover {
            background-color: #e8ecff;
            border-color: #888;
            color: #888;
        }        
        .stTabs [aria-selected="true"] {
            background-color: #888 !important;
            color: white !important;
            border-color: #888 !important;
            font-weight: 600;
        }
        /* Under Contruction page */
        .under-construction {
            text-align: center;
            padding: 100px 20px;
        }        
        .under-construction h1 {
            font-size: 4rem;
            margin-bottom: 20px;
        }        
        .under-construction h2 {
            color: #7290ff;
            font-size: 2rem;
            margin-bottom: 20px;
        }        
        .under-construction p {
            font-size: 1.2rem;
            color: #666;
            margin-bottom: 40px;
        }        
        .feature-box {
            background-color: #f0f2f6;
            border-left: 4px solid #7290ff;
            padding: 20px;
            margin: 20px 0;
            border-radius: 8px;
        }
        </style>
    """, unsafe_allow_html=True)


def render_sidebar_navigation():
    """
    Render the sidebar navigation menu.
    """
    with st.sidebar:
        st.page_link('app.py', label='Home', icon='🏠')
        
        # Hydroelectric Plants
        st.page_link(
            'pages/hpp.py', 
            label='Hydroelectric Plants', 
            icon='💧'
        )

        # Wind farm
        st.page_link(
            'pages/wind.py', 
            label='Wind Farm', 
            icon='💨'
        )

        # PV system
        st.page_link(
            'pages/pv.py', 
            label='Photovoltaic System', 
            icon='☀️'
        )


def render_hpp_header(
    title: str,
    subtitle: str,
    description: Optional[str] = None
):
    """
    Render a standardized HPP page header.
    
    Parameters:
    -----------
    title : str
        Main title of the page
    subtitle : str
        Subtitle describing the plant type
    description : str, optional
        Additional description or information
    """
    st.markdown(f"### {title}")
    st.markdown(f"*{subtitle}*")
    
    if description:
        st.info(description)


def render_hpp_footer(
    plant_name: str,
    plant_type: str,
    years_range: tuple,
    total_records: int
):
    """
    Render a standardized HPP page footer.
    
    Parameters:
    -----------
    plant_name : str
        Full name of the hydroelectric plant
    plant_type : str
        Description of plant type (e.g., "2 Units | Pumped Storage")
    years_range : tuple
        Tuple of (start_year, end_year)
    total_records : int
        Total number of records in filtered data
    """
    from datetime import datetime
    
    st.markdown("---")
    st.markdown(f"""
    <div style='text-align: center; color: #666; padding: 20px;'>
        <p><strong>{plant_name}</strong></p>
        <p>{plant_type}</p>
        <p>Data: {years_range[0]} - {years_range[1]} | Records: {total_records:,}</p>
    </div>
    """, unsafe_allow_html=True)


def render_kpi_metrics(stats: dict, metrics_config: list):
    """
    Render KPI metrics in a standardized format.
    
    Parameters:
    -----------
    stats : dict
        Dictionary containing calculated statistics
    metrics_config : list
        List of dicts with metric configurations. Each dict should have:
        - 'label': str - Metric label
        - 'key': str - Key in stats dict
        - 'format': str - Format string (e.g., '{:.1f} GWh')
        - 'help': str - Help text for the metric
    
    Example:
    --------
    metrics_config = [
        {
            'label': 'Total Production',
            'key': 'total_production',
            'format': '{:.1f} GWh',
            'help': 'Total energy production'
        },
        ...
    ]
    """
    st.markdown("### 📊 Key Performance Indicators")
    
    cols = st.columns(len(metrics_config))
    
    for col, config in zip(cols, metrics_config):
        with col:
            value = stats.get(config['key'], 0)
            formatted_value = config['format'].format(value)
            st.metric(
                config['label'],
                formatted_value,
                help=config.get('help', '')
            )


def render_info_box(title: str, content: dict, icon: str = "ℹ️"):
    """
    Render an information box with key-value pairs.
    
    Parameters:
    -----------
    title : str
        Title of the info box
    content : dict
        Dictionary of key-value pairs to display
    icon : str
        Emoji icon for the box
    """
    info_text = f"**{icon} {title}**\n\n"
    for key, value in content.items():
        info_text += f"**{key}:** {value}  \n"
    
    st.sidebar.info(info_text)


def create_download_button(
    data,
    filename: str,
    label: str = "Download Data",
    file_format: str = "csv"
):
    """
    Create a standardized download button.
    
    Parameters:
    -----------
    data : pd.DataFrame or str
        Data to download
    filename : str
        Name of the file to download
    label : str
        Button label
    file_format : str
        File format ('csv', 'excel', 'json')
    """
    import pandas as pd
    from io import BytesIO
    
    if file_format == "csv":
        if isinstance(data, pd.DataFrame):
            csv = data.to_csv(index=False)
            st.download_button(
                label=label,
                data=csv,
                file_name=filename,
                mime="text/csv"
            )
    elif file_format == "excel":
        if isinstance(data, pd.DataFrame):
            buffer = BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                data.to_excel(writer, index=False)
            
            st.download_button(
                label=label,
                data=buffer.getvalue(),
                file_name=filename,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    elif file_format == "json":
        if isinstance(data, pd.DataFrame):
            json_str = data.to_json(orient='records', indent=2)
            st.download_button(
                label=label,
                data=json_str,
                file_name=filename,
                mime="application/json"
            )


def render_wind_header(title, subtitle):
    """Render wind farm header."""
    st.title(title)
    st.markdown(f"*{subtitle}*")


def render_wind_kpi_metrics(stats, turbine_id=None):
    """Render wind KPI metrics."""
    if turbine_id:
        st.subheader(f"Turbine {turbine_id} - Key Metrics")
    else:
        st.subheader("Farm Key Metrics")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        if 'avg_power_kw' in stats:
            st.metric("Avg Power", f"{stats['avg_power_kw']:.1f} kW")
    
    with col2:
        if 'total_energy_mwh' in stats:
            st.metric("Total Energy", f"{stats['total_energy_mwh']:.1f} MWh")
    
    with col3:
        if 'avg_capacity_factor' in stats:
            st.metric("Capacity Factor", f"{stats['avg_capacity_factor']:.1f}%")
    
    with col4:
        if 'availability' in stats:
            st.metric("Availability", f"{stats['availability']:.1f}%")
    
    with col5:
        if 'total_alarms' in stats:
            st.metric("Total Alarms", f"{stats['total_alarms']}")


def render_wind_footer(turbine_count, selected_turbine, total_records):
    """Render wind farm footer."""
    st.markdown("---")
    
    footer_text = f"""
    <div style='text-align: center; color: #666; padding: 20px;'>
        <p><strong>Wind Farm Analytics Dashboard</strong></p>
        <p>Turbines: {turbine_count} | """
    
    if selected_turbine:
        footer_text += f"Selected: {selected_turbine} | "
    
    footer_text += f"Records: {total_records:,}</p>"
    footer_text += """
        <p>Decision Support Systems Laboratory | National Technical University of Athens</p>
    </div>
    """
    
    st.markdown(footer_text, unsafe_allow_html=True)
