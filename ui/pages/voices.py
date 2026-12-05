import streamlit as st
from calc import config
from logic import voices
from .. import components as c


def _comments(df, items, expert=True):
    st.markdown("##### Apa kata donor sendiri?")
    if not voices.has_comments(df):
        st.caption("Tambahkan kolom **komentar** (teks bebas) untuk melihat tema yang sering muncul.")
        return
    rep = voices.comment_report(df, items)
    st.caption(f"{rep['n_comments']} dari {rep['n_total']} responden menulis komentar. Dianalisis per klausa dengan kamus kata kunci sederhana, jadi anggap sebagai petunjuk.")
    s = rep["summary"]
    c.stacked_bars(s, "Layanan", ["Negatif", "Positif", "Netral"], {"Negatif": "#DC2626", "Positif": "#16A34A", "Netral": c.GREY}, "Jumlah klausa")
    if expert:
        show = s[["Layanan", "Positif", "Negatif", "Netral", "% negatif", "Nilai survei"]].set_index("Layanan")
        st.dataframe(show.style.format({"% negatif": "{:.0%}", "Nilai survei": "{:.2f}"}), width="stretch")
        st.caption("Cocokkan: layanan dengan % negatif tinggi tapi nilai survei tinggi (atau sebaliknya) layak dicek lebih jauh.")
    else:
        worst = s.sort_values("% negatif", ascending=False).iloc[0]
        st.info(f"Layanan yang paling sering dikeluhkan di komentar: **{worst['Layanan']}** ({worst['% negatif']:.0%} komentar negatif).")
    parsed = rep["parsed"]
    with st.expander("Baca komentar asli"):
        a, b = st.columns(2)
        names = {**items, "lainnya": "Lainnya"}
        tema = a.selectbox("Tema", [t for t in names if t in set(parsed["tema"])], format_func=names.get)
        sent = b.selectbox("Sentimen", ["Negatif", "Positif", "Netral"])
        sel = parsed[(parsed["tema"] == tema) & (parsed["sentimen"] == sent)]
        st.caption(f"{len(sel)} klausa")
        for k in sel["klausa"].head(15):
            st.write(f"- {k}")


def _trend(df, items, expert=True):
    st.markdown("##### Apakah makin baik dari waktu ke waktu?")
    if not voices.has_trend(df):
        st.caption("Tambahkan kolom **tanggal** dengan sedikitnya dua bulan berbeda untuk melihat tren dan membandingkan periode.")
        return
    t = voices.trend_report(df, items)
    names, means = t["names"], t["means"]
    pick = st.multiselect("Tampilkan", list(means.columns[1:]), default=["Niat kembali", "Kepuasan umum"])
    if pick:
        c.lines(means.index, {p: means[p] for p in pick})
    if expert:
        st.dataframe(means.round(2), width="stretch")
    tt = t["test"].copy()
    tt["Tren"] = [("naik" if r > 0 else "turun") + (" (nyata)" if p < 0.05 else " (belum nyata)") if r == r else "-"
                  for r, p in zip(tt["rho"], tt["p Holm"])]
    if not expert:
        for _, r in tt.iterrows():
            if r["Variabel"] in pick and r["rho"] == r["rho"]:
                st.write(f"- **{r['Variabel']}** cenderung {'naik' if r['rho'] > 0 else 'turun'}"
                         + (" dan perubahannya nyata." if r["p Holm"] < 0.05 else ", tetapi belum cukup bukti bahwa ini bukan kebetulan."))
        return
    st.markdown("**Uji tren** (korelasi Spearman, p dikoreksi Holm karena banyak variabel diuji sekaligus)")
    c.corr_bars(tt["Variabel"], tt["rho"], tt["p Holm"])
    st.caption("Batang ke kanan = cenderung naik, ke kiri = cenderung turun. Hitam = nyata setelah koreksi Holm, abu = belum cukup bukti.")
    st.dataframe(tt.round(3).set_index("Variabel"), width="stretch")
    with st.expander("Bandingkan dua periode (sebelum vs sesudah perbaikan)"):
        a, b = st.columns(2)
        p = t["periods"]
        pa, pb = a.selectbox("Periode A (sebelum)", p, index=0), b.selectbox("Periode B (sesudah)", p, index=len(p) - 1)
        if pa == pb:
            st.info("Pilih dua periode yang berbeda.")
        else:
            cmp = voices.compare(t["data"], pa, pb, t["cols"], names)
            cmp["Hasil"] = cmp["p Holm"].map(lambda x: "Berbeda nyata" if x < 0.05 else "Belum terbukti berbeda")
            c.dumbbell(cmp["Variabel"], cmp["Rerata A"], cmp["Rerata B"], f"Periode {pa}", f"Periode {pb}")
            st.caption("Lingkaran kosong = periode A, lingkaran hitam = periode B; garis menunjukkan arah dan besar perubahan (angka sama dengan kolom Rerata di tabel).")
            st.dataframe(cmp.round(3).set_index("Variabel"), width="stretch")


def render(expert: bool = True):
    c.header("Komentar & tren" if expert else "Suara donor",
             "Tema komentar terbuka, tren dari waktu ke waktu, dan perbandingan dua periode." if expert
             else "Apa kata donor di komentar, dan apakah layanan makin baik dari waktu ke waktu.")
    got = c.need_data()
    if got is None:
        return
    df, items = got
    _comments(df, items, expert)
    st.divider()
    _trend(df, items, expert)
