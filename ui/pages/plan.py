import streamlit as st
from calc import config
from logic import plan
from .. import components as c, data_panel, theme


def render(expert: bool = True):
    c.header("Berapa form yang perlu dibagikan?", "Isi satu hal saja, hasilnya langsung muncul di bawah.")
    with c.card():
        mode = st.radio("Anda punya data apa?", ["Hanya perkiraan jumlah donor", "Catatan jam kedatangan donor"], horizontal=True)
        if mode.startswith("Hanya"):
            cols = st.columns(len(config.DEFAULT_SESSIONS))
            counts = {s: col.number_input(f"Donor sesi {s}", 0, 100000, 300) for s, col in zip(config.DEFAULT_SESSIONS, cols)}
            st.caption("Perkiraan jumlah donor selama seluruh survei")
        else:
            times = st.session_state.get("arrivals")
            if times is None:
                st.info("Belum ada catatan jam kedatangan. Masukkan lewat panel Kelola data (tab Kedatangan donor).")
                st.button("Kelola data", type="primary", icon=":material/upload_file:", on_click=data_panel.request, key="plan_manage")
                return
            with st.spinner("Mengelompokkan per sesi..."):
                counts = plan.counts_from_times(times, config.DEFAULT_SESSIONS)
            if plan.outside_count(counts):
                st.info(f"{plan.outside_count(counts)} kedatangan jatuh di luar jam sesi dan tidak dihitung dalam pembagian form.")
        l, r = st.columns([4, 1])
        level = l.select_slider("Seberapa teliti?", list(plan.PRECISION), value="Standar (disarankan)")
        with r:
            c.info("Apa ini?", "Makin teliti, makin banyak form yang harus dibagikan. **Standar** cukup untuk sebagian besar kebutuhan.")

    rows = plan.make_plan(counts, level)
    st.session_state["plan_donors"] = sum(x["Perkiraan donor"] for x in rows)
    k_items = len(st.session_state.get("items") or config.ITEMS)
    pooled = plan.pooled(rows, k_items)
    with c.card():
        st.markdown("**Rencana form yang dibagikan**")
        st.markdown(theme.form_plan(rows, pooled, k_items, expert), unsafe_allow_html=True)
    for w in plan.warnings(rows, k_items):
        st.warning(w)
    if not pooled["ok"]:
        best = plan.cheapest_precision(counts, k_items)
        if best:
            st.caption(f"Tingkat ketelitian paling hemat yang memenuhi minimum: **{best}**.")
        else:
            st.caption("Dengan jumlah donor sekarang, minimum belum tercapai di tingkat ketelitian mana pun. Perpanjang periode survei.")
