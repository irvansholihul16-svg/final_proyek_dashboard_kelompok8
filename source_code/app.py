from pathlib import Path
import streamlit as st

# KONFIGURASI HALAMAN
st.set_page_config(
    page_title="Database Analytics Dashboard",
    page_icon="📊",
    layout="wide",
)

# LOAD CSS GLOBAL
BASE_DIR = Path(__file__).resolve().parent

css_file = BASE_DIR / "assets" / "style.css"

if css_file.exists():
    with open(css_file, encoding="utf-8") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True,
        )

# DAFTAR HALAMAN
pages = [
    st.Page("pages/overview.py", title="Overview", icon="🏠", default=True),
    st.Page("pages/chinook.py", title="Database Chinook", icon="🎼"),
    st.Page("pages/classicmodels.py", title="Database Classicmodels", icon="🚘"),
    st.Page("pages/tentang.py", title="Tentang", icon="👥"),
]

# NAVIGASI
nav = st.navigation(
    pages,
    position="hidden",
)

# SIDEBAR
with st.sidebar:

    st.markdown(
        """
        <div class="brand">
            <span class="brand-ico">📊</span>
            <span>
                Database<br>
                Analytics Dashboard
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    for page in pages:
        st.page_link(page)

# RENDER HALAMAN
nav.run()