import streamlit as st
from calc import config
from logic import insights, segments
from .. import components as c


def _segment_section(df, items):
    avail = segments.available(df)
    st.markdown("##### Siapa yang paling kurang berniat kembali?")
    extra = [n for k, n in avail.items() if k != config.SESSION_COL]
    if not extra:
        st.caption("Data belum punya kolom segmen. Tambahkan kolom **donor_baru**, **usia**, **jenis_kelamin**, atau **gol_darah** untuk membandingkan kelompok donor.")
    seg = st.selectbox("Kelompokkan berdasarkan", list(avail), format_func=avail.get)
    s = segments.summarize(df, seg)
    t = s["table"]
    if s["missing"]:
        st.caption(f"{s['missing']} responden tidak punya data {avail[seg].lower()} dan tidak ikut dihitung.")
    overall = float((df[config.OUTCOME] >= config.THRESHOLD).mean())
    c.forest(t["Kelompok"], t["% niat kembali"], t["Bawah 95%"], t["Atas 95%"], sig=[not (lo <= overall <= hi) for lo, hi in zip(t["Bawah 95%"], t["Atas 95%"])],
             ref=overall, ref_text=f"semua donor {overall:.0%}", xtitle=f"% donor dengan niat kembali ≥ {config.THRESHOLD}", pct=True)
    st.caption("Titik = persentase tiap kelompok, garis = selang 95%. Titik hitam = selang tidak memuat angka seluruh donor (garis putus-putus), jadi kelompok itu berbeda dari rata-rata.")
    show = t.set_index("Kelompok")
    st.dataframe(show.style.format({"Rerata niat kembali": "{:.2f}", "Rerata kepuasan": "{:.2f}", "% niat kembali": "{:.1%}",
                                    "Bawah 95%": "{:.1%}", "Atas 95%": "{:.1%}"}), width="stretch")
    st_, pt = s["score_test"], s["prop_test"]
    sig = (st_["p"] < 0.05) or (pt["p"] < 0.05)
    st.markdown(f"**Apakah bedanya nyata?** {'Ya, ada perbedaan antar kelompok.' if sig else 'Belum terbukti berbeda.'}")
    st.caption(f"Skor niat ({st_['test']}): p = {c.pfmt(st_['p'])}. Persentase niat ≥ {config.THRESHOLD} (chi-kuadrat): p = {c.pfmt(pt['p'])}, Cramér's V = {pt['v']:.2f}.")
    if t["n"].min() < config.MIN_GROUP:
        st.warning(f"Ada kelompok dengan kurang dari {config.MIN_GROUP} responden. Selang keyakinannya lebar, jangan ambil kesimpulan tegas.")
    with st.expander("Prioritas perbaikan per kelompok"):
        pr = segments.priorities_by_segment(df, items, seg)
        for col, (g, p) in zip(st.columns(len(pr)), pr.items()):
            with c.card(parent=col):
                st.markdown(f"**{g}**")
                if p is None:
                    st.caption("Data kurang")
                else:
                    for i, x in enumerate(p, 1):
                        st.write(f"{i}. {x['item']} ({x['skor']})")


def _behavior_section(df):
    st.markdown("##### Berniat vs benar-benar kembali")
    if not segments.has_behavior(df):
        st.caption("Tambahkan kolom **kembali_nyata** (1 = sudah kembali, 0 = belum) dan opsional **hari_kembali** untuk menguji apakah niat benar-benar jadi kedatangan.")
        return
    b = segments.behavior_report(df)
    r, lg, t = b["rates"], b["logit"], b["table"]
    m1, m2, m3 = st.columns(3)
    m1.metric(f"Niat ≥ {config.THRESHOLD}: benar kembali", f"{r['rate_hi']:.0%}", f"n = {r['n_hi']}", delta_color="off")
    m2.metric(f"Niat < {config.THRESHOLD}: benar kembali", f"{r['rate_lo']:.0%}", f"n = {r['n_lo']}", delta_color="off")
    m3.metric("AUC niat", f"{lg['auc']:.2f}", help="0,5 = niat tidak berguna menebak siapa yang kembali, 1 = sempurna.")
    left, right = st.columns(2)
    with left:
        st.markdown("**% benar kembali menurut skor niat** (sesuai tabel)")
        c.bar_ci(t["Niat"].astype(str), t["% kembali"], t["Bawah 95%"], t["Atas 95%"], title="% benar-benar kembali")
    with right:
        st.markdown(f"**Kurva ROC** (AUC {lg['auc']:.2f})")
        d = df.dropna(subset=["kembali_nyata"])
        c.roc(d["kembali_nyata"], d[config.OUTCOME], lg["auc"])
    st.caption(f"Setiap kenaikan 1 poin niat melipatkan peluang kembali sekitar **{lg['or']:.2f}×** (selang 95%: {lg['lo']:.2f} sampai {lg['hi']:.2f}, p = {c.pfmt(lg['p'])}). "
               f"Beda dua kelompok (Fisher): p = {c.pfmt(r['p_fisher'])}.")
    gap = 1 - r["rate_hi"]
    st.info(f"Artinya sekitar **{gap:.0%}** donor yang mengaku berniat kembali ternyata tidak kembali. "
            "Angka ini otomatis dipakai di simulasi (halaman Hasil) agar perkiraannya tidak terlalu optimis.")
    iv = b["interval"]
    if iv["n"]:
        st.markdown("**Berapa lama sampai kembali?** (hanya donor yang sudah kembali)")
        c.ecdf(iv["values"], marks=(60, 90, 120))
        w = iv["within"]
        st.caption(f"Median {iv['median']:.0f} hari (separuh tengah: {iv['q25']:.0f} sampai {iv['q75']:.0f}). Kembali dalam 60 hari: {w[60]:.0%}, 90 hari: {w[90]:.0%}, 120 hari: {w[120]:.0%}. "
                   "Donor yang belum kembali tidak ikut, jadi persentase ini cenderung terlalu tinggi.")


def render():
    c.header("Segmen donor & perilaku nyata", "Bandingkan kelompok donor, dan cek apakah niat benar-benar jadi kedatangan.")
    got = c.need_data()
    if got is None:
        return
    df, items = got
    _segment_section(df, items)
    st.divider()
    _behavior_section(df)
