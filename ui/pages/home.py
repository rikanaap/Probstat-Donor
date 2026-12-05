"""Beranda Menu Utama: sapaan, ringkasan angka, layanan yang perlu diperhatikan, dan grafik singkat."""
import streamlit as st
from calc import config
from logic import insights
from .. import components as c, data_panel, nav, theme

ICONS = {"alur": "alt_route", "daftar": "app_registration", "tunggu": "schedule", "ramah": "sentiment_satisfied",
         "tusuk": "vaccines", "ruang": "weekend", "makanan": "restaurant"}
SORTS = ["Prioritas", "Nilai terendah", "Nilai tertinggi"]


def _fix(key: str):
    """Tombol 'Simulasikan' di tiap layanan: buka halaman Hasil dengan layanan itu sudah terpilih."""
    st.session_state["sim_choice"] = [key]
    st.session_state.pop("sim", None)
    nav.go(page="Hasil", mode=nav.UTAMA)


def _level_tag(score: float) -> str:
    text, color = insights.level(score)
    cls = {"green": "good", "orange": "mid", "red": "bad"}[color]
    return f"<span class='tag {cls}'>{text}</span>"


def _promo():
    with c.card(key="promo_card"):
        t, art = st.columns([3, 2], vertical_alignment="center")
        with t:
            st.markdown("<div class='promo'><div><div class='h-title'>Butuh analisis lebih dalam?</div>"
                        "<p>Menu Ahli berisi uji statistik, segmen donor, tren, dan antrean.</p></div></div>", unsafe_allow_html=True)
            st.button("Buka Menu Ahli", type="primary", on_click=nav.go, kwargs={"mode": nav.AHLI}, key="open_expert")
        art.markdown(f"<div class='promo' style='justify-content:center'>{theme.BOOK_ART}</div>", unsafe_allow_html=True)


def _empty():
    left, right = st.columns([3, 2], gap="large")
    with left:
        theme.hero("Halo! 👋", "Cari tahu apa yang membuat donor mau datang lagi. Mulai dari memasukkan hasil survei.")
        with c.card():
            st.markdown("#### Mulai dari mana?")
            st.markdown("1. **Rencana**: hitung berapa form yang perlu dibagikan.\n2. **Kelola data**: masukkan hasil survei lewat ikon di sisi kanan layar, lalu buka **Hasil** untuk melihat layanan yang perlu diperbaiki.\n3. **Laporan**: unduh ringkasan untuk dibagikan.")
            a, b = st.columns(2)
            a.button("Unggah data survei", type="primary", width="stretch", on_click=data_panel.request, key="start_up")
            b.button("Hitung jumlah form", width="stretch", on_click=nav.go, kwargs={"page": "Rencana"}, key="start_plan")
    with right:
        a, b = st.columns(2)
        with a:
            theme.stat("–", "responden")
        with b:
            theme.stat("–", "berniat kembali")
        _promo()


def render():
    rep, df, items = st.session_state.get("report"), st.session_state.get("data"), st.session_state.get("items")
    if rep is None:
        return _empty()
    n = len(df)
    pct = float((df[config.OUTCOME] >= config.THRESHOLD).mean()) * 100
    q_level, _ = rep["quality"]
    top_names = [p["item"] for p in rep["top"]]
    scores = rep["scores"]  # Series: label -> nilai

    left, right = st.columns([3, 2], gap="large")
    with left:
        theme.hero("Halo! 👋", f"Fokus utama saat ini: <b>{top_names[0]}</b>. Senang melihat Anda lagi.")
        with c.card(key="nextstep"):
            a, b, d = st.columns([0.7, 4, 1.6], vertical_alignment="center")
            a.markdown(theme.ring(pct), unsafe_allow_html=True)
            b.markdown(f"<div class='svc'>Coba simulasi perbaikan<small>Saat ini {pct:.0f}% donor berniat kembali. Lihat berapa tambahannya jika layanan diperbaiki.</small></div>", unsafe_allow_html=True)
            d.button("Lanjut", type="primary", width="stretch", on_click=nav.go, kwargs={"page": "Hasil"}, key="next_sim")

        st.markdown("##### Layanan")
        sort = st.segmented_control("Urutkan", SORTS, default=SORTS[0], label_visibility="collapsed", key="home_sort") or SORTS[0]
        key_of = {v: k for k, v in items.items()}
        names = list(scores.index)
        if sort == "Prioritas":
            names = top_names + [x for x in sorted(names, key=lambda x: scores[x]) if x not in top_names]
        else:
            names = sorted(names, key=lambda x: scores[x], reverse=(sort == "Nilai tertinggi"))
        for i, name in enumerate(names):
            k = key_of.get(name, name)
            with c.card(key=f"svc_{i}"):
                a, b, m, t, d = st.columns([0.8, 3, 1.3, 1.6, 2.3], vertical_alignment="center")
                a.markdown(theme.icon(ICONS.get(k, "task_alt")), unsafe_allow_html=True)
                sub = "Prioritas perbaikan" if name in top_names else "Layanan"
                b.markdown(f"<div class='svc'>{name}<small>{sub}</small></div>", unsafe_allow_html=True)
                m.markdown(f"<span class='score'>{scores[name]:.1f} <small>/ 5</small></span>", unsafe_allow_html=True)
                t.markdown(_level_tag(float(scores[name])), unsafe_allow_html=True)
                d.button("Simulasikan", type="primary", width="stretch", on_click=_fix, args=(k,), key=f"fix_{i}")

    with right:
        a, b = st.columns(2)
        with a:
            theme.stat(format(n, ","), "responden<br>menjawab survei")
        with b:
            theme.stat(q_level, "kualitas<br>data")
        st.markdown("##### Statistik donor")
        show = st.segmented_control("Tampilkan", ["Kepuasan", "Niat kembali"], default="Kepuasan", label_visibility="collapsed", key="home_stat") or "Kepuasan"
        col = config.SATISFACTION if show == "Kepuasan" else config.OUTCOME
        m = df.groupby(config.SESSION_COL)[col].mean()
        order = [s for s in config.DEFAULT_SESSIONS if s in m.index] + [s for s in m.index if s not in config.DEFAULT_SESSIONS]
        m = m.loc[order]
        c.spark(m.index, m.values, f"{show} (1-5)")
        st.caption(f"Rata-rata per sesi survei. Sesi {rep['sessions']['rendah']} paling rendah.")
        _promo()
