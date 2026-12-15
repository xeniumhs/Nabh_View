import streamlit as st


st.set_page_config(
    page_title="नभ View | Atmospheric Moisture Transport Explorer",
    page_icon="N",
    layout="wide",
    initial_sidebar_state="collapsed",
)

dashboard = st.Page(
    "src/dashboard.py",
    title="नभ View",
    icon=":material/explore:",
    default=True,
)
methodology = st.Page(
    "pages/2_Methodology.py",
    title="Methodology",
    icon=":material/science:",
)

navigation = st.navigation(
    [dashboard, methodology],
    position="top",
)
navigation.run()
