import pandas as pd
import streamlit as st
from calc import config
from calc import reliability
from logic import insights
from .. import components as c, data_panel
from . import simulate


def _model_check(rep):
    d = rep["diag"]
    m1, m2, m3 = st.columns(3)
    m1.metric("R²", f"{d['r2']:.2f}", help="Bagian variasi niat kembali yang dijelaskan 7 pertanyaan.")
    m2.metric("R² disesuaikan", f"{d['adj_r2']:.2f}")
    m3.metric("VIF tertinggi", f"{d['max_vif']:.1f}", help="Di atas 5: antar pertanyaan saling tumpang tindih, koefisien kurang stabil.")
    t = d["table"].copy()
    c.coef_vif(t)
    st.caption("Kiri: titik = perkiraan pengaruh tiap pertanyaan, garis = selang 95%. Titik hitam = nyata (p < 0,05); selang yang menyentuh garis 0 berarti belum terbukti. "
               "Kanan: VIF di atas 5 (merah) menandakan tumpang tindih antar pertanyaan.")
    t["Berpengaruh?"] = t["p"].map(lambda p: "Ya" if p < 0.05 else "Belum terbukti")
    t["p"] = t["p"].map(c.pfmt)
    st.dataframe(t.round(3), width="stretch")
    if d["max_vif"] > 5:
        st.warning("VIF tinggi: beberapa pertanyaan bergerak bersamaan, sehingga pengaruh masing-masing sulit dipisahkan.")
    if d["r2"] < 0.2:
        st.warning("Model hanya menjelaskan sedikit variasi niat kembali. Ada faktor lain yang belum terukur.")
    st.caption("Koefisien = perubahan niat kembali (skala 1-5) untuk kenaikan 1 poin layanan, dengan layanan lain tetap. "
               "Yang 'Belum terbukti' selang keyakinannya mencakup 0, jadi jangan diprioritaskan hanya karena angkanya.")


def _bayes(df):
    st.caption("Proporsi donor berniat kembali (nilai ≥ 4) per sesi. Prior Beta(a, b) = keyakinan awal sebelum melihat data. "
               "Beta(1, 1) berarti tidak berpihak. Berguna saat responden per sesi masih sedikit.")
    a, b = st.columns(2)
    pa, pb = a.slider("Prior a (anggap sudah 'ya')", 0.5, 20.0, 1.0, 0.5), b.slider("Prior b (anggap sudah 'tidak')", 0.5, 20.0, 1.0, 0.5)
    t = insights.bayes_by_session(df, pa, pb)
    c.beta_density([(r["Sesi"], pa + r["_k"], pb + r["n"] - r["_k"]) for _, r in t.iterrows()])
    st.caption("Tiap kurva = keyakinan tentang proporsi donor berniat kembali di sesi itu. Kurva sempit = data banyak; kurva yang tidak saling tumpang tindih = sesi benar-benar berbeda.")
    show = t.drop(columns="_k").set_index("Sesi")
    st.dataframe(show.style.format({col: "{:.1%}" for col in show.columns if col != "n"}), width="stretch")
    sessions = list(t["Sesi"])
    if len(sessions) >= 2:
        x, y = st.columns(2)
        s1, s2 = x.selectbox("Sesi pertama", sessions, index=0), y.selectbox("Dibanding sesi", sessions, index=1)
        if s1 != s2:
            st.info(f"Peluang proporsi niat kembali sesi **{s1}** lebih tinggi daripada **{s2}**: **{insights.session_beats(df, s1, s2, pa, pb):.0%}**.")


def render(expert: bool = True):
    c.header("Apa yang perlu diperbaiki?", "Lihat layanan mana yang paling perlu diperbaiki berdasarkan hasil survei." if not expert
             else "Prioritas perbaikan, diagnostik model, konsistensi pertanyaan, uji antar sesi, dan simulasi.")
    rep, df, items = st.session_state.get("report"), st.session_state.get("data"), st.session_state.get("items")
    if rep is None:
        c.empty_state("Belum ada hasil", "Masukkan hasil survei lewat panel **Kelola data**. Belum punya? Pakai data contoh di panel yang sama.")
        st.button("Kelola data", type="primary", icon=":material/upload_file:", on_click=data_panel.request, key="res_manage")
        return
    for n in st.session_state.get("notes", []):
        st.caption(f"ℹ️ {n}")

    top, (q_level, q_text) = rep["top"], rep["quality"]
    with c.card():
        st.markdown(f"<div class='hero'>Fokus utama: <b>{top[0]['item']}</b><br>"
                    f"<span class='small'>Nilai rata-rata {top[0]['skor']} dari 5, dan paling berpengaruh pada keinginan donor kembali.</span></div>",
                    unsafe_allow_html=True)
        l, r = st.columns([5, 1])
        l.caption(f"Kualitas data: **{q_level}**. {q_text}")
        with r:
            c.info("Arti?", "Menunjukkan apakah jawaban sudah cukup banyak dan konsisten untuk dipercaya. Kalau **Kurang**, kumpulkan lebih banyak form dulu.")

    st.markdown("##### Tiga hal yang perlu diperbaiki")
    for col, p in zip(st.columns(len(top)), top):
        text, color = insights.level(p["skor"])
        with c.card(parent=col):
            st.markdown(f"**{p['item']}**")
            st.metric("Nilai", f"{p['skor']} / 5", label_visibility="collapsed")
            st.markdown(f":{color}[{text}]")

    if not expert:
        st.markdown("##### Nilai semua layanan")
        c.score_chart(rep["scores"], insights.level)
        s = rep["sessions"]
        st.caption(f"Sesi **{s['rendah']}** paling kurang memuaskan, **{s['tinggi']}** paling baik." if s["nyata"]
                   else "Kepuasan antar sesi relatif sama.")
        st.caption("Butuh uji statistik, model, atau perbandingan lebih rinci? Buka **Menu Ahli**.")
        simulate.render(df, items, top, expert=False)
        return
    with st.expander("Lihat nilai semua layanan"):
        c.score_chart(rep["scores"], insights.level)
    with st.expander("Seberapa bisa dipercaya? (model & konsistensi pertanyaan)"):
        _model_check(rep)
        st.markdown("**Konsistensi pertanyaan**")
        c.reliability(rep["consistency"], reliability.cronbach_alpha(df[list(items)]))
        st.dataframe(rep["consistency"].round(3).set_index("Item"), width="stretch")
        st.caption("Alpha jika dihapus yang lebih tinggi dari alpha keseluruhan, atau korelasi item-total di bawah 0,3, menandakan pertanyaan itu kurang sejalan dengan yang lain.")
    with st.expander("Bandingkan antar sesi"):
        s = rep["sessions"]
        st.write(f"Sesi **{s['rendah']}** paling kurang memuaskan, **{s['tinggi']}** paling baik." if s["nyata"]
                 else "Kepuasan antar sesi relatif sama.")
        c.box_by_group(df, config.SESSION_COL, config.SATISFACTION, order=list(s["skor"]))
        st.caption("Kotak = separuh tengah jawaban kepuasan, garis di kotak = median, berlian = rerata (angka sama dengan tabel).")
        st.dataframe(pd.Series(s["skor"], name="Kepuasan (1-5)"), width="stretch")
        if len(s["pairwise"]):
            st.markdown("**Mana yang berbeda?** (uji berpasangan, p sudah dikoreksi Holm)")
            pw = s["pairwise"].copy()
            pw["Berbeda?"] = pw["p Holm"].map(lambda p: "Ya" if p < 0.05 else "Tidak")
            st.dataframe(pw.round(3), width="stretch", hide_index=True)
    with st.expander("Peluang niat kembali per sesi (Bayesian)"):
        _bayes(df)

    simulate.render(df, items, top, expert=True)
