import os
import sys
import streamlit as st
from pathlib import Path
import warnings
warnings.filterwarnings('ignore', category=RuntimeWarning)

# Add project root to path
current_dir = os.path.dirname(os.path.realpath(__file__))
sys.path.append(str(Path(current_dir).parent))

from dashboard.utils.ui_components import (
    apply_custom_css,
    render_sidebar_navigation
)

# Page configuration
st.set_page_config(
    page_title="EnerTEF - RES Analytics",
    layout="wide",
    page_icon="♻️",
    initial_sidebar_state="expanded"
)


def main():
    """Main application entry point."""

    # Apply custom CSS
    apply_custom_css()
    
    # Render sidebar navigation
    render_sidebar_navigation()

    # Header
    st.title("♻️ EnerTEF - Renewable Energy Systems Analytics")
    
    st.markdown("""
    **Comprehensive monitoring and analytics platform for renewable energy installations in Greece.**  
    Track performance, analyze trends, and optimize operations across hydroelectric, wind, and solar facilities.
    """)
    
    st.markdown("---")
    
    # Main Energy Sources Section
    st.header("Renewable Energy Sources")
    st.markdown("Select an energy source to access detailed analytics and monitoring dashboards.")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="hpp-card"><a href="hpp" target = "_self" style="color: #fff; text-decoration: none;">
            <h3>💧 Hydroelectric Power</h3>
            <p><strong>Facilities:</strong> 3 Plants</p>
            <p><strong>Available Analytics:</strong></p>
            <ul>
                <li>Production Monitoring</li>
                <li>Water Management</li>
                <li>Efficiency Analysis</li>
                <li>Operational Performance</li>
            </ul>
        </a></div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="wind-card"><a href="wind" target = "_self" style="color: #fff; text-decoration: none;">
            <h3>💨 Wind Energy</h3>
            <p><strong>Facilities:</strong> Coming Soon</p>
            <p><strong>Planned Features:</strong></p>
            <ul>
                <li>Wind Farm Analytics</li>
                <li>Turbine Monitoring</li>
                <li>Wind Speed Forecasting</li>
                <li>Performance Metrics</li>
            </ul>
        </a></div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="pv-card"><a href="pv" target = "_self" style="color: #fff; text-decoration: none;">
            <h3>☀️ Solar Energy</h3>
            <p><strong>Facilities:</strong> Coming Soon</p>
            <p><strong>Planned Features:</strong></p>
            <ul>
                <li>PV Farm Analytics</li>
                <li>Panel Monitoring</li>
                <li>Irradiance Analysis</li>
                <li>Efficiency Tracking</li>
            </ul>
        </a></div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Platform Capabilities
    st.header("Platform Capabilities")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **Data Analytics**
        - Historical trend analysis
        - Multi-year comparisons
        - Seasonal pattern detection
        - Performance benchmarking
        - Statistical summaries
        - Production forecasting
        - Weather correlation analysis
        """)
    
    with col2:
        st.markdown("""
        **Operational Monitoring**
        - Data visualization
        - Production metrics tracking
        - Equipment performance (turbines, panels, generators)
        - Efficiency indicators
        - Capacity factor analysis
        - Availability & downtime tracking
        - Alert & notification systems
        """)
    
    with col3:
        st.markdown("""
        **Resource Management**
        - Water flow & reservoir management
        - Wind speed & direction tracking
        - Solar irradiance monitoring
        - Environmental condition analysis
        - Resource optimization algorithms
        - Energy storage coordination
        - Grid integration management
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 20px;'>
        <p><strong>EnerTEF Renewable Energy Systems Analytics Platform</strong></p>
        <p>Decision Support Systems Laboratory | National Technical University of Athens</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
