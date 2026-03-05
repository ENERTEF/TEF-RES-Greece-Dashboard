import streamlit as st
from dashboard.utils.ui_components import (
    apply_custom_css,
    render_sidebar_navigation
)

st.set_page_config(
    page_title="EnerTEF - Wind Farm",
    layout="wide",
    page_icon="♻️",
    initial_sidebar_state="expanded"
)

def main():
    apply_custom_css()
    render_sidebar_navigation()
    
    # Page title
    st.title("TEF-RES - Wind Farm")
    st.markdown("Select a turbine to view detailed analytics and performance data")
    
    # Turbine selection buttons
    col1, col2, col3, col4, col5 = st.columns(5)
    
    turbine_options = {
        'all': {'icon': '', 'label': 'All Turbines'},
        'KR01': {'icon': '', 'label': 'Turbine KR01'},
        'KR02': {'icon': '', 'label': 'Turbine KR02'},
        'KR03': {'icon': '', 'label': 'Turbine KR03'},
        'KR04': {'icon': '', 'label': 'Turbine KR04'}
    }
    
    # Initialize session state for selected turbine
    if 'selected_turbine' not in st.session_state:
        st.session_state.selected_turbine = 'all'
    
    with col1:
        if st.button(
            f"{turbine_options['all']['icon']} {turbine_options['all']['label']}", 
            use_container_width=True,
            type="primary" if st.session_state.selected_turbine == 'all' else "secondary",
            key="turbine_all"
        ):
            st.session_state.selected_turbine = 'all'
            st.rerun()
    
    with col2:
        if st.button(
            f"{turbine_options['KR01']['icon']} {turbine_options['KR01']['label']}", 
            use_container_width=True,
            type="primary" if st.session_state.selected_turbine == 'KR01' else "secondary",
            key="turbine_kr01"
        ):
            st.session_state.selected_turbine = 'KR01'
            st.rerun()
    
    with col3:
        if st.button(
            f"{turbine_options['KR02']['icon']} {turbine_options['KR02']['label']}", 
            use_container_width=True,
            type="primary" if st.session_state.selected_turbine == 'KR02' else "secondary",
            key="turbine_kr02"
        ):
            st.session_state.selected_turbine = 'KR02'
            st.rerun()
    
    with col4:
        if st.button(
            f"{turbine_options['KR03']['icon']} {turbine_options['KR03']['label']}", 
            use_container_width=True,
            type="primary" if st.session_state.selected_turbine == 'KR03' else "secondary",
            key="turbine_kr03"
        ):
            st.session_state.selected_turbine = 'KR03'
            st.rerun()
    
    with col5:
        if st.button(
            f"{turbine_options['KR04']['icon']} {turbine_options['KR04']['label']}", 
            use_container_width=True,
            type="primary" if st.session_state.selected_turbine == 'KR04' else "secondary",
            key="turbine_kr04"
        ):
            st.session_state.selected_turbine = 'KR04'
            st.rerun()
    
    st.markdown("---")
    
    # Load the appropriate turbine module and render
    selected_turbine = st.session_state.selected_turbine
    
    if selected_turbine == 'all':
        from dashboard.pages.wind_modules import all_turbines
        all_turbines.render()
    else:
        from dashboard.pages.wind_modules import individual_turbine
        individual_turbine.render(selected_turbine)

if __name__ == '__main__':
    main()