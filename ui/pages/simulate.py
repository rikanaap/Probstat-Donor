import streamlit as st
from calc import config
from logic import scenario, segments
from .. import components as c

MODELS = {"Regresi linear (sederhana, cepat)": "ols", "Ordered logit (lebih cocok untuk skala 1-5)": "ordinal"}


def _result(r, items, expert=True):
    bs, n = r["boot"], r["total"]
    lo, hi = bs["ci_extra"]
    if expert:
        st.success(f"Perkiraan: bertambah sekitar **{r['donor_tambahan']:+.0f} donor kembali** per periode "
                   f"(selang 95% bootstrap: **{lo:.0f} sampai {hi:.0f} donor**). Peluang tambahan benar-benar positif: **{bs['prob_positive']:.0%}**.")
    else:
        st.success(f"Perkiraan: bertambah sekitar **{r['donor_tambahan']:+.0f} donor kembali** per periode "
                   f"(kemungkinan antara **{lo:.0f} dan {hi:.0f} donor**).")
    m1, m2 = st.columns(2)
    m1.metric("Donor kembali (saat ini)", f"{r['exp0']:.0f} orang", f"{r['p0']:.1%} berniat kembali" + (f", konversi {r['conversion']:.0%}" if r["conversion"] < 1 else ""),
              delta_color="off")
    m2.metric("Setelah perbaikan", f"{r['exp1']:.0f} orang", f"{r['donor_tambahan']:+.0f} orang ({r['p1']:.1%})")
    if expert:
        st.markdown("**Sebaran hasil simulasi** (tiap batang = hasil satu ulangan bootstrap)")
        c.histogram(bs["extra"], "Tambahan donor kembali", ci=bs["ci_extra"], point=r["donor_tambahan"])
        pl, ph = bs["pred_ci1"]
        st.caption(f"Jumlah donor yang kembali setelah perbaikan, dari {n} orang hadir: kemungkinan antara **{pl:.0f} dan {ph:.0f}** "
                   f"(95%, simulasi Binomial dengan peluang hasil bootstrap, {bs['B_used']} ulangan).")
    st.markdown("**Layanan mana yang paling berdampak?** (tiap layanan dinaikkan sendirian)")
    s = r["sens"].copy()
    c.tornado(s["Layanan"], s["extra_donors"].values)
    st.caption("Batang merah = naiknya layanan itu tidak menambah donor menurut model, biasanya karena pengaruhnya memang tidak terbukti.")
    st.warning("**Baca dengan hati-hati.** Ini hubungan antar jawaban survei, bukan bukti bahwa memperbaiki layanan pasti menambah donor. "
               "Yang diukur juga niat, bukan kedatangan nyata.")


def render(df, items, top, expert: bool = True):
    st.markdown("##### Coba bayangkan: kalau diperbaiki?")
    conv_obs = segments.observed_conversion(df)
    with c.card():
        with st.form("sim_form"):
            if "sim_choice" not in st.session_state or not set(st.session_state["sim_choice"]) <= set(items):
                st.session_state["sim_choice"] = [p["key"] for p in top]
            choice = st.multiselect("Layanan yang diperbaiki", list(items), format_func=items.get, key="sim_choice")
            a, b = st.columns(2)
            step = a.slider("Naik berapa nilai?", 0.5, 2.0, 1.0, 0.5)
            total = b.number_input("Jumlah orang yang hadir", 1, 100000, min(100000, max(1, int(st.session_state.get("plan_donors", 300)))),
                                   help="Otomatis terisi dari perkiraan jumlah donor di halaman Rencana.")
            d, e = st.columns(2) if expert else (None, st.container())
            model = MODELS[d.radio("Model", list(MODELS))] if expert else "ols"
            if conv_obs is not None:
                use_obs = e.checkbox(f"Sesuaikan dengan kedatangan nyata ({conv_obs:.0%} donor berniat kembali benar-benar kembali)", value=True)
                conv = conv_obs if use_obs else 1.0
            else:
                conv = e.slider("Berapa % yang berniat benar-benar kembali?", 20, 100, 100, 5,
                                help="Tidak ada kolom kembali_nyata di data, jadi isi perkiraan sendiri. 100% = niat dianggap pasti kembali.") / 100
            go = st.form_submit_button("Hitung perkiraan", type="primary")
        if go:
            if not choice:
                st.warning("Pilih minimal satu layanan.")
            else:
                boot = 150 if model == "ordinal" else 500
                with st.spinner(f"Menghitung perkiraan ({boot} ulangan bootstrap)..." + (" Model ordered logit butuh sekitar setengah menit." if model == "ordinal" else "")):
                    try:
                        st.session_state["sim"] = scenario.what_if(df, items, choice, step, int(total), model, conv, boot)
                    except RuntimeError as ex:
                        st.error(str(ex))
        r = st.session_state.get("sim")
        if r is None:
            st.info("Atur pilihan di atas, lalu tekan **Hitung perkiraan**.")
            return
        _result(r, items, expert)
        if not expert:
            return
        c.info("Landasan Statistik",
               "- **Regresi linear (OLS)** atau **ordered logit** menghitung pengaruh tiap layanan.\n"
               "- **Distribusi normal residual** (OLS) atau **logistik** (ordered logit) memberi peluang niat kembali ($Y \\ge 4$).\n"
               "- **Bootstrap**: responden diambil ulang dengan pengembalian ratusan kali, model dihitung ulang tiap kali. "
               "Dengan begitu ketidakpastian koefisien ikut terhitung dan sebelum-sesudah dibandingkan pada responden yang sama.\n"
               "- **Binomial(N, p)** mensimulasikan jumlah donor yang benar-benar hadir.")
