"""Navigasi: sidebar hitam, saklar Menu Utama / Menu Ahli, dan perpindahan halaman."""
import streamlit as st

from . import theme

UTAMA, AHLI = "Menu Utama", "Menu Ahli"


def go(page: str | None = None, mode: str | None = None):
    """Dipakai sebagai on_click tombol: pindah halaman dan/atau mode tanpa menulis ulang kunci widget."""
    if mode:
        st.session_state["mode"] = mode
    if page:
        st.session_state[f"nav_{st.session_state.get('mode', UTAMA)}"] = page


def sidebar(registry: dict) -> tuple:
    """registry = {mode: {halaman: (ikon material, fungsi render)}}. Mengembalikan (mode, halaman)."""
    with st.sidebar:
        st.markdown(f"<div class='brand'>{theme.LOGO}<div><b>Donor Kembali</b><small>Analisis survei donor</small></div></div>"
                    "<div class='side-label'>Tampilan</div>", unsafe_allow_html=True)
        with st.container(key="modeswitch"):
            mode = st.radio("Tampilan", list(registry), key="mode", label_visibility="collapsed")
        st.markdown("<div class='side-label'>Halaman</div>", unsafe_allow_html=True)
        pages = registry[mode]
        with st.container(key="navmenu"):
            page = st.radio("Halaman", list(pages), key=f"nav_{mode}", label_visibility="collapsed",
                            format_func=lambda p: f"{pages[p][0]} {p}")
    return mode, page
