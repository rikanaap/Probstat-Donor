import streamlit as st
from logic import export
from .. import components as c


def render():
    c.header("Laporan", "Unduh hasil analisis sebagai PDF.")
    rep = st.session_state.get("report")
    got = c.need_data()
    if got is None:
        return
    df, items = got
    secs = export.sections(df, items, rep, st.session_state.get("sim"), st.session_state.get("queue_lines"))
    st.download_button("Unduh laporan (PDF)", export.to_pdf(secs), "laporan_donor_kembali.pdf", mime="application/pdf",
                       type="primary", width="stretch", icon=":material/download:")
