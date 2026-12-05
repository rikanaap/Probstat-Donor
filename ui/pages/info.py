"""Halaman Informasi: contoh berkas, cara menyiapkan data, indikator, dan FAQ."""
import re
from html import escape

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from calc import config
from logic import synthetic
from .. import components as c

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

# Penjelasan indikator bawaan: (apa yang diukur, contoh pertanyaan di form)
ITEM_HELP = {
    "alur": ("Seberapa jelas urutan langkah dan petunjuk dari datang sampai pulang.", "Alur donor (dari daftar sampai selesai) mudah dipahami."),
    "daftar": ("Kecepatan dan kemudahan mengisi data di loket pendaftaran.", "Proses pendaftaran berlangsung cepat."),
    "tunggu": ("Lama antre dibanding yang dianggap wajar.", "Waktu menunggu giliran masih wajar bagi saya."),
    "ramah": ("Sikap, kesabaran, dan kesopanan petugas.", "Petugas melayani dengan ramah dan sabar."),
    "tusuk": ("Rasa nyaman dan keterampilan saat penusukan jarum.", "Penusukan jarum terasa nyaman."),
    "ruang": ("Kebersihan, suhu, dan tempat duduk di ruang istirahat.", "Ruang istirahat bersih dan nyaman."),
    "makanan": ("Makanan dan minuman setelah donor.", "Makanan dan minuman yang diberikan memuaskan."),
}
OPTIONAL_HELP = {
    "tanggal": ("Tanggal pengisian survei (contoh 2025-01-06).", "Tren per bulan dan perbandingan dua periode"),
    "komentar": ("Jawaban terbuka berupa kalimat bebas.", "Tema dan sentimen komentar (Suara donor)"),
    "donor_baru": ("Baru atau Ulang.", "Segmen: donor baru vs donor ulang"),
    "usia": ("Angka usia dalam tahun.", "Segmen: kelompok usia (<25, 25-34, 35-44, 45+)"),
    "jenis_kelamin": ("Laki-laki atau Perempuan.", "Segmen: jenis kelamin"),
    "gol_darah": ("A, B, AB, atau O.", "Segmen: golongan darah"),
    "kembali_nyata": ("1 bila donor benar-benar datang lagi, 0 bila belum.", "Niat vs kedatangan nyata"),
    "hari_kembali": ("Jumlah hari sampai donor kembali.", "Jarak hari sampai kembali"),
}


def frame(url: str, title: str, height: int = 560):
    """Iframe dengan bingkai ala jendela browser. URL kosong -> bingkai kosong bertuliskan petunjuk."""
    url = (url or "").strip()
    ok = url.startswith(("http://", "https://"))
    shown = escape(url) if ok else "link belum diisi"
    body = (f"<iframe src='{escape(url, quote=True)}' title='{escape(title, quote=True)}' loading='lazy' allowfullscreen></iframe>" if ok else
            "<div class='empty'><b>Link belum diisi</b><span>Isi di calc/config.py agar contoh tampil di sini.</span></div>")
    components.html(f"""
<style>
 body{{margin:0;font-family:Poppins,'Segoe UI',system-ui,sans-serif}}
 .win{{border:1px solid #E6E6EA;border-radius:18px;overflow:hidden;background:#fff;height:{height - 4}px;display:flex;flex-direction:column}}
 .bar{{display:flex;align-items:center;gap:.7rem;background:#F5F5F7;padding:.6rem .9rem;border-bottom:1px solid #E6E6EA}}
 .dots{{display:flex;gap:.35rem}} .dots i{{width:11px;height:11px;border-radius:50%;background:#D5D6DB;display:block}}
 .url{{flex:1;background:#fff;border-radius:999px;padding:.28rem .9rem;font-size:.78rem;color:#6B6B75;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
 iframe{{flex:1;width:100%;border:0}}
 .empty{{flex:1;display:grid;place-content:center;text-align:center;gap:.3rem;color:#8A8A93;font-size:.9rem}}
 .empty b{{color:#0B0B0C;font-size:1.05rem}}
</style>
<div class='win'><div class='bar'><div class='dots'><i></i><i></i><i></i></div><div class='url'>{shown}</div></div>{body}</div>""",
                    height=height)
    if ok:
        st.link_button("Buka di tab baru", url, icon=":material/open_in_new:")


def _step(n: int, text: str):
    """Satu langkah bernomor. Teks di dalam blok HTML tidak diproses markdown, jadi **tebal** dan `kode` diubah ke HTML di sini."""
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
    st.markdown(f"<div class='step'><span class='n'>{n}</span><div>{text}</div></div>", unsafe_allow_html=True)


def _tab_excel():
    st.markdown("Contoh tabel hasil survei yang siap diunggah. Satu baris adalah satu responden.")
    frame(config.EXAMPLE_EXCEL_URL, "Contoh Excel data survei")
    st.download_button("Unduh contoh Excel (.xlsx)", synthetic.sample_xlsx(), "contoh_data_sintetis.xlsx", mime=XLSX,
                       type="primary", help="Data buatan (simulasi) lengkap dengan kolom opsional.")


def _tab_gform():
    st.markdown("Contoh Google Form untuk mengumpulkan survei. Hasilnya bisa diekspor ke Excel lalu diunggah ke aplikasi ini.")
    frame(config.EXAMPLE_GFORM_URL, "Contoh Google Form survei donor", height=640)
    with st.expander("Tips membuat form"):
        st.markdown("- Pakai tipe pertanyaan **Skala linier** dari 1 sampai 5 (1 = sangat tidak puas, 5 = sangat puas).\n"
                    "- Tulis satu hal per pertanyaan, jangan digabung.\n"
                    "- Wajibkan semua pertanyaan skala agar tidak ada sel kosong.\n"
                    "- Tambahkan pertanyaan sesi (Pagi/Siang/Sore) sebagai pilihan ganda.")


def _tab_prepare():
    st.markdown("##### Langkah menyiapkan data")
    _step(1, "**Buat form survei.** Beri satu pertanyaan skala 1-5 untuk setiap indikator layanan, lalu tambahkan pertanyaan **kepuasan** dan **niat kembali**.")
    _step(2, "**Tandai sesi** (misalnya Pagi, Siang, Sore) pada setiap jawaban. Caranya bisa lewat satu pertanyaan pilihan ganda, atau dengan membuat satu form per sesi.")
    _step(3, "**Ekspor jawaban** ke Excel atau CSV. Di Google Form: buka tab Respons, pilih Tautkan ke Sheets, lalu Unduh sebagai .xlsx.")
    _step(4, "**Ganti judul kolom** menjadi nama pendek huruf kecil tanpa spasi, pakai garis bawah bila perlu (misalnya `niat_kembali`). Ikuti tabel di bawah.")
    _step(5, "**Periksa isinya.** Satu baris untuk satu responden, nilai hanya angka bulat 1-5, dan tidak ada sel kosong.")
    _step(6, "**Unggah data.** Buka panel **Kelola data** lewat ikon di sisi kanan layar, pilih file, lalu tekan **Analisis data**.")

    st.markdown("##### Kolom yang dikenali")
    rows = [("sesi", "Wajib", "Nama sesi, teks", "Pagi"),
            ("kepuasan", "Wajib", "Angka 1-5", "4"),
            ("niat_kembali", "Wajib", "Angka 1-5 (4 ke atas dihitung berniat kembali)", "5"),
            ("(nama bebas)", "Wajib minimal 2", "Satu kolom per indikator, angka 1-5", "ramah = 4")]
    rows += [(k, "Opsional", d, "") for k, (d, _) in OPTIONAL_HELP.items()]
    st.dataframe(pd.DataFrame(rows, columns=["Nama kolom", "Status", "Isi", "Contoh"]), hide_index=True, width="stretch")

    st.markdown("##### Contoh baris data")
    st.dataframe(pd.DataFrame([
        {"sesi": "Pagi", "alur": 4, "daftar": 5, "tunggu": 3, "ramah": 5, "tusuk": 4, "ruang": 4, "makanan": 3, "kepuasan": 4, "niat_kembali": 5},
        {"sesi": "Siang", "alur": 3, "daftar": 3, "tunggu": 2, "ramah": 4, "tusuk": 4, "ruang": 3, "makanan": 3, "kepuasan": 3, "niat_kembali": 3},
    ]), hide_index=True, width="stretch")
    c.info("Apa yang terjadi bila ada baris bermasalah?",
           "Baris dengan sel kosong, nilai di luar 1-5, atau sesi kosong **dibuang** dan dilaporkan setelah analisis. File tidak ditolak seluruhnya. "
           "Minimal tersisa 10 baris valid.")


def _tab_indicators():
    st.markdown("Indikator adalah aspek layanan yang dinilai donor dengan skala 1-5. Aplikasi mencari tahu indikator mana yang paling memengaruhi niat donor untuk kembali.")
    st.markdown("##### Indikator bawaan")
    st.dataframe(pd.DataFrame([(k, config.ITEMS[k], *ITEM_HELP[k]) for k in config.ITEMS],
                              columns=["Kolom", "Indikator", "Yang diukur", "Contoh pernyataan di form"]),
                 hide_index=True, width="stretch")
    st.markdown("##### Hasil yang dinilai")
    st.markdown(f"- **{config.SATISFACTION}**: kepuasan keseluruhan (1-5).\n"
                f"- **{config.OUTCOME}**: seberapa besar niat untuk donor lagi (1-5). Ini yang dijelaskan oleh indikator.")
    st.markdown("##### Kolom opsional dan fitur yang terbuka")
    st.dataframe(pd.DataFrame([(k, d, f) for k, (d, f) in OPTIONAL_HELP.items()], columns=["Kolom", "Isi", "Membuka fitur"]),
                 hide_index=True, width="stretch")
    with c.card():
        st.markdown("#### Bisa menambah indikator lain?")
        st.markdown("**Bisa.** Tambahkan kolom baru di Excel, aplikasi mengenalinya otomatis tanpa mengubah kode. Syaratnya:")
        st.markdown("- Isinya angka **1-5** (setidaknya 80% baris terisi angka itu).\n"
                    "- Namanya bukan nama kolom khusus (sesi, kepuasan, niat_kembali, dan kolom opsional di atas).\n"
                    "- Gunakan nama pendek dengan garis bawah, misalnya `parkir` atau `toilet_bersih`. Judul tampilan dibuat otomatis (\"Toilet bersih\").\n"
                    "- Jumlah indikator minimal 2. Makin banyak indikator, makin banyak responden yang dibutuhkan (lihat halaman Rencana).")
        st.markdown("Indikator tambahan ikut dihitung di skor layanan, prioritas, analisis pengaruh, dan simulasi. Komentar bebas yang menyinggungnya "
                    "masuk ke tema \"lainnya\", karena pencocokan kata kunci komentar hanya disiapkan untuk 7 indikator bawaan.")


FAQ = [
    ("Format file apa yang bisa diunggah?", "Excel (.xlsx, .xls) atau CSV. Baris pertama harus berisi judul kolom."),
    ("Berapa jumlah responden yang dibutuhkan?",
     "Gunakan halaman **Rencana**. Untuk 7 indikator, total minimal sekitar 111 form; makin banyak indikator, makin banyak yang dibutuhkan. "
     "Tiap sesi sebaiknya minimal 30 form agar perbandingan antar sesi bisa dipercaya."),
    ("Boleh memakai skala selain 1-5?", "Belum. Skala lain (misalnya 1-4 atau 1-10) harus diubah dulu ke 1-5 sebelum diunggah, kalau tidak barisnya dibuang."),
    ("Kolom opsional wajib diisi semua?", "Tidak. Tanpa kolom opsional, analisis inti tetap jalan; fitur terkait (segmen, tren, komentar) saja yang tidak muncul."),
    ("Bagaimana kalau ada jawaban kosong?", "Barisnya dibuang dan jumlahnya dilaporkan. Wajibkan semua pertanyaan skala di form agar tidak ada yang hilang."),
    ("Apa beda Menu Utama dan Menu Ahli?",
     "Menu Utama memakai bahasa sehari-hari dan langsung ke tindakan. Menu Ahli menambah uji statistik, diagnostik model, segmen, tren, dan antrean. Datanya sama."),
    ("Data saya disimpan di mana?", "Hanya selama sesi browser berjalan. Menutup halaman atau memuat ulang akan menghapusnya, jadi unduh Laporan bila perlu."),
    ("Apakah data contoh itu nyata?", "Bukan. Data contoh dibuat secara simulasi hanya untuk mencoba aplikasi."),
    ("Bisa menambah indikator lain?", "Bisa, selama berupa kolom angka 1-5. Lihat tab Indikator untuk syarat lengkapnya."),
]


def _tab_faq():
    for q, a in FAQ:
        with st.expander(q):
            st.markdown(a)


def render():
    c.header("Informasi", "Contoh berkas, cara menyiapkan data, daftar indikator, dan pertanyaan yang sering muncul.")
    tabs = st.tabs(["Contoh Excel", "Contoh Google Form", "Menyiapkan data", "Indikator", "FAQ"])
    for tab, fn in zip(tabs, (_tab_excel, _tab_gform, _tab_prepare, _tab_indicators, _tab_faq)):
        with tab:
            fn()
