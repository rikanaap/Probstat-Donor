"""Konstanta aplikasi. Ubah di sini, bukan di tempat lain."""
ITEMS = {
    "alur": "Kejelasan alur",
    "daftar": "Kecepatan pendaftaran",
    "tunggu": "Lama menunggu",
    "ramah": "Keramahan petugas",
    "tusuk": "Kenyamanan penusukan",
    "ruang": "Kenyamanan ruang istirahat",
    "makanan": "Kualitas makanan/minuman",
}
SATISFACTION = "kepuasan"
OUTCOME = "niat_kembali"
SESSION_COL = "sesi"
THRESHOLD = 4  # niat kembali dianggap "ya" jika nilai >= 4
DEFAULT_SESSIONS = {"Pagi": (6, 11), "Siang": (11, 15), "Sore": (15, 20)}  # jam mulai, jam selesai

# Kolom wajib: sesi, kepuasan, niat_kembali + minimal 2 kolom pertanyaan (skala 1-5).
REQUIRED_BASE = [SESSION_COL, SATISFACTION, OUTCOME]
REQUIRED_COLS = [SESSION_COL, *ITEMS, SATISFACTION, OUTCOME]  # kolom lengkap bawaan (dipakai untuk templat)

# Kolom opsional: membuka fitur segmentasi, perilaku nyata, komentar, dan tren.
OPTIONAL_COLS = ["tanggal", "komentar", "donor_baru", "usia", "jenis_kelamin", "gol_darah",
                 "kembali_nyata", "hari_kembali"]
DERIVED_COLS = ["periode", "usia_kelompok"]
RESERVED = {*REQUIRED_BASE, *OPTIONAL_COLS, *DERIVED_COLS}

SEGMENTS = {  # kolom -> nama tampilan
    "sesi": "Sesi",
    "donor_baru": "Status donor",
    "usia_kelompok": "Kelompok usia",
    "jenis_kelamin": "Jenis kelamin",
    "gol_darah": "Golongan darah",
}
MIN_GROUP = 30  # minimal responden per kelompok untuk analisis prioritas per segmen

# ---------- Halaman Informasi & Pengembang ----------
# Link PLACEHOLDER (acak). Ganti dengan link sebenarnya, atau kosongkan ("") untuk menampilkan bingkai kosong.
# Excel   : Google Sheets > Bagikan > "Siapa saja yang memiliki link" > Berkas > Bagikan > Publikasikan ke web > Sematkan.
# GForm   : Google Form > Kirim > ikon <> (Sematkan HTML) > salin isi src="..." saja.
EXAMPLE_EXCEL_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vR9HD7CB0y0izRZ2NbBTvvGrscAWkfxEIsBkeU9T-VwU7HcLEUzYzR7mfV9cNAwxlhE5d2vJl8R9vBc/pubhtml?gid=1372383915&amp;single=true&amp;widget=true&amp;headers=false"
EXAMPLE_GFORM_URL = "https://forms.gle/Kou25WygvSRFvnz86"

TEAM_NAME = "Mainan Data"
SUPERVISOR = {"nama": "Dr. Muh. Asriadi AM, S.Pd., M.Pd.", "peran": "Dosen Pengampu", "foto": "pa adi.png"}
# Foto anggota: taruh file di folder assets/team/ lalu isi nama berkasnya di "foto". Nama dan NIM di bawah masih contoh.
TEAM = [
    {"nama": "Najwa Salsabila Putri", "nim": "2402755", "foto": "najwa.png"},
    {"nama": "Siti Masdariah", "nim": "2402934", "foto": "masda.png"},
    {"nama": "Harmoni Natanael Simatupang", "nim": "2406261", "foto": "harmoni.JPG"},
]
