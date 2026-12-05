"""Panel 'Kelola data' (popup): satu tempat untuk mengunggah, mengganti, dan menghapus semua file data."""
import streamlit as st

from calc import config
from logic import data_io, report, synthetic

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
ACCEPT = ["xlsx", "xls", "csv"]
RESET_KEYS = ("sim", "queue_lines", "sim_choice")


def request():
    """on_click tombol mana pun: buka panel."""
    st.session_state["data_open"] = True


def toggle():
    st.session_state["data_open"] = not st.session_state.get("data_open", False)


def _load_survey(raw):
    """Validasi, bersihkan, hitung. Mengembalikan True bila berhasil."""
    with st.status("Memproses data...", expanded=True) as status:
        st.write("Memeriksa dan membersihkan isi file...")
        df, items, notes, errs = data_io.prepare(raw)
        if errs:
            status.update(label="Isi file belum sesuai", state="error")
            st.error("\n\n".join(errs))
            return False
        st.write("Menghitung hasil...")
        st.session_state.update({"data": df, "items": items, "notes": notes, "report": report.build(df, items)})
        for k in RESET_KEYS:
            st.session_state.pop(k, None)
        status.update(label="Selesai", state="complete")
    return True


def _read(up):
    try:
        return data_io.read_table(up)
    except Exception:
        st.error("File tidak bisa dibaca. Pastikan formatnya Excel atau CSV yang benar.")
        return None


def _survey_tab():
    df = st.session_state.get("data")
    if df is not None:
        st.success(f"Data aktif: **{format(len(df), ',').replace(',', '.')}** responden, sesi {', '.join(sorted(df[config.SESSION_COL].unique()))}.")
    else:
        st.info("Belum ada data survei.")
    up = st.file_uploader("Unggah hasil survei (Excel atau CSV)" if df is None else "Ganti dengan file lain (Excel atau CSV)", type=ACCEPT, key="up_survey")
    st.caption("Wajib: sesi, kepuasan, niat_kembali, dan minimal 2 kolom pertanyaan (angka 1-5). Panduan lengkap ada di menu Informasi.")
    run = st.button("Analisis data", type="primary", disabled=up is None, width="stretch", key="run_survey")
    st.download_button("Unduh contoh data (Excel)", synthetic.sample_xlsx(), "contoh_data_sintetis.xlsx", mime=XLSX, width="stretch",
                      help="Data buatan untuk mencoba aplikasi, sudah berisi kolom opsional.")
    if run:
        raw = _read(up)
        if raw is not None and _load_survey(raw):
            st.rerun()
    if st.button("Pakai data contoh (demo)", width="stretch", key="demo_survey"):
        if _load_survey(synthetic.generate({s: 90 for s in config.DEFAULT_SESSIONS})):
            st.rerun()
    if st.button("Hapus data survei", width="stretch", disabled=df is None, key="clear_survey"):
        for k in ("data", "items", "notes", "report", *RESET_KEYS):
            st.session_state.pop(k, None)
        st.rerun()


def _arrivals_tab():
    have = st.session_state.get("arrivals")
    if have is not None:
        st.success(f"Catatan kedatangan aktif: **{format(len(have), ',').replace(',', '.')}** baris.")
    else:
        st.info("Belum ada catatan kedatangan. Dipakai di halaman Rencana dan Antrean.")
    up = st.file_uploader("Unggah catatan jam kedatangan (Excel atau CSV, kolom 'timestamp')", type=ACCEPT, key="up_arrivals")
    run = st.button("Pakai file ini", type="primary", disabled=up is None, width="stretch", key="run_arrivals")
    st.download_button("Unduh contoh (Excel)", synthetic.sample_arrivals_xlsx(), "contoh_jam_kedatangan_donor.xlsx", mime=XLSX, width="stretch",
                      help="Kolom 'timestamp' berisi tanggal dan jam donor datang.")
    if run:
        t = _read(up)
        if t is not None:
            t.columns = [str(x).strip().lower() for x in t.columns]
            if "timestamp" not in t.columns:
                st.error("Kolom 'timestamp' tidak ditemukan di file.")
            else:
                st.session_state["arrivals"] = t["timestamp"]
                st.session_state.pop("queue_lines", None)
                st.rerun()
    if st.button("Pakai data contoh (demo)", width="stretch", key="demo_arrivals"):
        st.session_state["arrivals"] = synthetic.generate_arrivals()
        st.session_state.pop("queue_lines", None)
        st.rerun()
    if st.button("Hapus catatan kedatangan", width="stretch", disabled=have is None, key="clear_arrivals"):
        st.session_state.pop("arrivals", None)
        st.session_state.pop("queue_lines", None)
        st.rerun()


def panel():
    """Panel kanan yang bisa dilipat. Dipanggil sebelum halaman dirender supaya data baru langsung terpakai."""
    open_ = st.session_state.get("data_open", False)
    if not open_:
        with st.container(key="datapanel_closed"):
            st.button("", icon=":material/database:", on_click=toggle, key="dp_open", help="Kelola data")
        return
    with st.container(key="datapanel_open"):
        h, x = st.columns([4, 1], vertical_alignment="center")
        h.markdown("<div class='dp-title'>Kelola data</div>", unsafe_allow_html=True)
        with x:
            st.button("", icon=":material/chevron_right:", on_click=toggle, key="dp_close", help="Tutup panel")
        st.caption("Semua file yang dipakai aplikasi diatur di sini. Halaman langsung memakai data terbaru.")
        t1, t2 = st.tabs(["Data survei", "Kedatangan"])
        with t1:
            _survey_tab()
        with t2:
            _arrivals_tab()
