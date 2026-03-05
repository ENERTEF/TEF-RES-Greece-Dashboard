import streamlit as st
from dashboard.utils.ui_components import (
    apply_custom_css,
    render_sidebar_navigation
)

st.set_page_config(
    page_title="EnerTEF - PV System",
    layout="wide",
    page_icon="♻️",
    initial_sidebar_state="expanded"
)

def main():
    apply_custom_css()
    render_sidebar_navigation()
    
    # Page title
    st.title("TEF-RES - PV System")
    st.markdown("Select a data type to view detailed analytics and performance data")
    
    # Data type selection buttons
    col1, col2, col3, col4 = st.columns(4)
    
    data_type_options = {
        'site': {'label': 'Site Aggregate'},
        'inverters': {'label': 'Inverters (24)'},
        'strings': {'label': 'Strings (DC)'},
        'sensors': {'label': 'Sensors'},
    }
    
    # Initialize session state for selected data type
    if 'selected_pv_type' not in st.session_state:
        st.session_state.selected_pv_type = 'site'
    
    with col1:
        if st.button(
            f"{data_type_options['site']['label']}", 
            use_container_width=True,
            type="primary" if st.session_state.selected_pv_type == 'site' else "secondary",
            key="pv_site"
        ):
            st.session_state.selected_pv_type = 'site'
            st.rerun()
    
    with col2:
        if st.button(
            f"{data_type_options['inverters']['label']}", 
            use_container_width=True,
            type="primary" if st.session_state.selected_pv_type == 'inverters' else "secondary",
            key="pv_inverters"
        ):
            st.session_state.selected_pv_type = 'inverters'
            st.rerun()
    
    with col3:
        if st.button(
            f"{data_type_options['strings']['label']}", 
            use_container_width=True,
            type="primary" if st.session_state.selected_pv_type == 'strings' else "secondary",
            key="pv_strings"
        ):
            st.session_state.selected_pv_type = 'strings'
            st.rerun()
    
    with col4:
        if st.button(
            f"{data_type_options['sensors']['label']}", 
            use_container_width=True,
            type="primary" if st.session_state.selected_pv_type == 'sensors' else "secondary",
            key="pv_sensors"
        ):
            st.session_state.selected_pv_type = 'sensors'
            st.rerun()
    
    # note: soiling data have been removed from the visualization as too detailed
    
    st.markdown("---")
    
    # Load the appropriate data type module and render
    selected_type = st.session_state.selected_pv_type
    
    if selected_type == 'site':
        from dashboard.pages.pv_modules import site
        site.render()
    elif selected_type == 'inverters':
        from dashboard.pages.pv_modules import inverters
        inverters.render()
    elif selected_type == 'strings':
        from dashboard.pages.pv_modules import strings
        strings.render()
    elif selected_type == 'sensors':
        from dashboard.pages.pv_modules import sensors
        sensors.render()

if __name__ == '__main__':
    main()