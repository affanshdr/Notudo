import streamlit as st


pg = st.navigation([
    st.Page("pages/home.py", title="Home"),
    st.Page("pages/perusahaan.py", title="Perusahaan"),
    st.Page("pages/settings.py", title="Settings"),

])


pg.run()




