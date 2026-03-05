import streamlit as st
from config import HPP_DATA_PATHS
from dashboard.utils.hpp_config import HPPConfig
from dashboard.utils.ui_components import (
    apply_custom_css,
    render_sidebar_navigation
)

st.set_page_config(
    page_title="EnerTEF - Hydroelectric Plants",
    layout="wide",
    page_icon="♻️",
    initial_sidebar_state="expanded"
)

def main():
    apply_custom_css()
    render_sidebar_navigation()
    
    # Page title
    st.title("TEF-RES - Hydroelectric Power Plants")
    st.markdown("Select a plant to view detailed analytics and performance data")
    
    # HPP Selection buttons
    col1, col2, col3 = st.columns(3)
    
    hpp_options = {
        'ilarionas': {'icon': '', 'label': 'Ilarionas HPP'},
        'asomata': {'icon': '', 'label': 'Asomata HPP'},
        'makrochori': {'icon': '', 'label': 'Makrochori HPP'}
    }
    
    # Initialize session state for selected HPP
    if 'selected_hpp' not in st.session_state:
        st.session_state.selected_hpp = 'ilarionas'
    
    with col1:
        if st.button(
            f"{hpp_options['ilarionas']['icon']} {hpp_options['ilarionas']['label']}", 
            use_container_width=True,
            type="primary" if st.session_state.selected_hpp == 'ilarionas' else "secondary",
            key="hpp_selector1"
        ):
            st.session_state.selected_hpp = 'ilarionas'
            st.rerun()
    
    with col2:
        if st.button(
            f"{hpp_options['asomata']['icon']} {hpp_options['asomata']['label']}", 
            use_container_width=True,
            type="primary" if st.session_state.selected_hpp == 'asomata' else "secondary",
            key="hpp_selector2"
        ):
            st.session_state.selected_hpp = 'asomata'
            st.rerun()
    
    with col3:
        if st.button(
            f"{hpp_options['makrochori']['icon']} {hpp_options['makrochori']['label']}", 
            use_container_width=True,
            type="primary" if st.session_state.selected_hpp == 'makrochori' else "secondary",
            key="hpp_selector3"
        ):
            st.session_state.selected_hpp = 'makrochori'
            st.rerun()
    
    st.markdown("---")
    
    # Load the appropriate HPP module and render
    selected_hpp = st.session_state.selected_hpp
    
    if selected_hpp == 'ilarionas':
        from dashboard.pages.hpp_modules import ilarionas
        ilarionas.render()
    elif selected_hpp == 'asomata':
        from dashboard.pages.hpp_modules import asomata
        asomata.render()
    elif selected_hpp == 'makrochori':
        from dashboard.pages.hpp_modules import makrochori
        makrochori.render()

if __name__ == '__main__':
    main()
