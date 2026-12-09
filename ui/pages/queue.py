import streamlit as st
from calc import config
from logic import queue
from .. import components as c, data_panel


def _times():
    """Catatan kedatangan dari panel Kelola data."""
    have = st.session_state.get("arrivals")
    if have is None:
        st.info("Belum ada catatan jam kedatangan donor. Masukkan lewat panel Kelola data (tab Kedatangan donor).")
        st.button("Kelola data", type="primary", icon=":material/upload_file:", on_click=data_panel.request, key="queue_manage")
    return have


def render():
    c.header("Antrean: berapa loket yang dibutuhkan?", "Donor datang acak (Poisson), dilayani satu per satu oleh beberapa loket (model M/M/c). Cocok untuk menjawab keluhan lama menunggu.")
    with c.card():
        times = _times()
    if times is None:
        return
    a = queue.analyze_arrivals(times)
    if a["empty"]:
        st.error("Tidak ada waktu kedatangan yang bisa dibaca di kolom 'timestamp'.")
        return

    st.markdown("##### Kapan donor paling ramai?")
    r = a["rates"]
    c.bars(r["Jam"].map(lambda h: f"{h}:00"), r["lambda (donor/jam)"], "Donor per jam", highlight=f"{a['peak_hour']}:00", fmt=lambda v: f"{v:.0f}")
    chk = a["check"]
    ok = chk["p"] == chk["p"] and chk["p"] >= 0.05
    st.caption(f"Rata-rata dari {a['days']} hari. Jam puncak: **{a['peak_hour']}:00** (≈ {a['lam_peak']:.0f} donor/jam). "
               + (f"Uji dispersi: kedatangan cukup sesuai Poisson (indeks {chk['index']:.2f}, p = {c.pfmt(chk['p'])}), model antrean wajar dipakai." if ok else
                  f"Uji dispersi: kedatangan lebih bergerombol dari Poisson (indeks {chk['index']:.2f}, p = {c.pfmt(chk['p'])}). Hasil di bawah cenderung terlalu optimis."))

    st.markdown("##### Atur skenario")
    opts = {f"Jam puncak ({a['peak_hour']}:00)": a["lam_peak"], **{f"Rerata sesi {s}": v for s, v in a["by_session"].items()}, "Isi sendiri": None}
    with c.card():
        l, m = st.columns(2)
        pick = l.selectbox("Beban yang dihitung", list(opts))
        lam = opts[pick] if opts[pick] is not None else m.number_input("Donor per jam", 1.0, 1000.0, float(round(a["lam_peak"])), 1.0)
        m.metric("Estimasi kedatangan pendonor", f"{lam:.0f} donor/jam") if opts[pick] is not None else None
        x, y, z = st.columns(3)
        service = x.number_input("Menit layanan per donor di satu loket", 1.0, 120.0, 15.0, 1.0, help="Rata-rata waktu satu donor dilayani, misalnya pemeriksaan awal.")
        servers = y.number_input("Jumlah loket sekarang", 1, 40, max(2, int(lam * service / 60) + 1))
        target = z.number_input("Target rata-rata tunggu (menit)", 1.0, 120.0, 15.0, 1.0)
    e = queue.evaluate(lam, service, int(servers), target)
    rho_txt = f"{min(e['rho'], 9.99):.0%}"
    if not e["stabil"]:
        st.error(f"Loket tidak cukup: utilisasi {rho_txt} (≥ 100%). Antrean akan terus memanjang. Tambah loket atau percepat layanan.")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Utilisasi loket", rho_txt)
    m2.metric("Peluang harus menunggu", f"{e['p_wait']:.0%}")
    m3.metric("Rerata tunggu", f"{e['wq_min']:.1f} menit" if e["stabil"] else "tak hingga")
    m4.metric(f"Tunggu > {target:.0f} menit", f"{e['p_over_target']:.0%}")
    if e["c_needed"]:
        txt = (f"Untuk rata-rata tunggu ≤ {target:.0f} menit di beban ini dibutuhkan minimal **{e['c_needed']} loket**"
               + (f" (kurang {e['c_needed'] - int(servers)} dari sekarang)." if e["c_needed"] > servers else ", sudah terpenuhi."))
    else:
        txt = "Target tidak tercapai sampai 60 loket. Cek lagi waktu layanan."
    st.success(txt)
    st.caption(f"Peluang kedatangan dalam satu jam melebihi kapasitas {int(servers) * 60 / service:.0f} donor: {e['p_overload']:.0%} (Poisson). "
               "Itu saat antrean menumpuk mendadak walau rata-ratanya aman.")
    cv = queue.curve(lam, service, max(int(servers) + 4, (e["c_needed"] or 0) + 2))
    c.wait_curve(list(cv["Loket"]), cv["Rerata tunggu (menit)"], target, int(servers))
    st.caption("Garis = rerata tunggu menurut jumlah loket. Garis putus-putus horizontal = target tunggu, garis titik-titik vertikal = jumlah loket sekarang. "
               "Jumlah loket yang tidak digambar berarti antrean tidak stabil (utilisasi ≥ 100%).")
    st.session_state["queue_lines"] = {
        "lines": [f"Beban: {pick}, {lam:.1f} donor/jam; layanan {service:.0f} menit/donor; {int(servers)} loket.",
                  f"Utilisasi {rho_txt}; peluang menunggu {e['p_wait']:.0%}; rerata tunggu "
                  + (f"{e['wq_min']:.1f} menit." if e["stabil"] else "tak hingga (antrean tidak stabil).")
                  + f" Peluang tunggu lebih dari {target:.0f} menit: {e['p_over_target']:.0%}.", txt.replace("**", ""),
                  f"Asumsi: kedatangan Poisson, layanan eksponensial, M/M/c. Indeks dispersi kedatangan {chk['index']:.2f} (p = {c.pfmt(chk['p'])})."],
        "table": cv}
    c.info("Asumsi model", "- Kedatangan **Poisson**: donor datang acak dan saling bebas.\n- Waktu layanan **eksponensial** dengan rata-rata tetap.\n"
           "- Semua loket sama, donor dilayani sesuai urutan datang.\n- Beban dianggap tetap selama satu jam. Kalau meleset, anggap hasil sebagai perkiraan kasar.")
