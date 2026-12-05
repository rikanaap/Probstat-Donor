import streamlit as st
from ui import data_panel, nav, theme
from ui.pages import about, home, info, plan, queue, report_page, result, segments, voices

st.set_page_config(page_title="Donor Kembali", page_icon="🩸", layout="wide", initial_sidebar_state="expanded")
theme.apply()


def _simple(fn):
    return lambda: fn(expert=False)


REGISTRY = {
    nav.UTAMA: {  # sederhana: bahasa awam, langsung ke tindakan
        "Beranda": (":material/home:", home.render),
        "Rencana": (":material/edit_note:", _simple(plan.render)),
        "Hasil": (":material/insights:", _simple(result.render)),
        "Suara donor": (":material/forum:", _simple(voices.render)),
        "Laporan": (":material/description:", report_page.render),
        "Informasi": (":material/info:", info.render),
        "Pengembang": (":material/groups_2:", about.render),
    },
    nav.AHLI: {  # lengkap: uji statistik, model, asumsi
        "Rencana": (":material/edit_note:", plan.render),
        "Hasil": (":material/insights:", result.render),
        "Segmen & perilaku": (":material/groups:", segments.render),
        "Komentar & tren": (":material/forum:", voices.render),
        "Antrean": (":material/schedule:", queue.render),
        "Laporan": (":material/description:", report_page.render),
        "Informasi": (":material/info:", info.render),
        "Pengembang": (":material/groups_2:", about.render),
    },
}

mode, page = nav.sidebar(REGISTRY)
data_panel.panel()
theme.topbar(mode, page)
REGISTRY[mode][page][1]()
