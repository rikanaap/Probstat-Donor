# Donor Kembali
Jalankan: `pip install -r requirements.txt` lalu `streamlit run app.py`
Tes: `pip install -r requirements-dev.txt` lalu `pytest`

- `calc/`  : rumus dan perhitungan murni (sampling, regresi, ordered logit, bootstrap, Bayesian, antrean M/M/c, teks, tren)
- `logic/` : alur kerja dan penerjemah hasil ke bahasa awam (juga ekspor Excel/PDF)
- `ui/`    : tampilan saja
- `tests/` : tes rumus (nilai bawaan Erlang C, M/M/1, Cochran) dan tes render tiap halaman

## Dua menu
Sidebar punya saklar **Menu Utama** dan **Menu Ahli**. Keduanya memakai data dan hasil yang sama, jadi bisa berpindah kapan saja.
- **Menu Utama** (bahasa awam): Beranda, Rencana, Hasil, Suara donor, Laporan. Tanpa p-value, tanpa pilihan model; simulasi memakai regresi linear dengan hasil berupa rentang donor tambahan.
- **Menu Ahli** (teknis): Rencana, Hasil (diagnostik model, konsistensi, uji antar sesi, Bayesian, simulasi bootstrap OLS/ordered logit), Segmen & perilaku, Komentar & tren, Antrean, Laporan.

Satu kode melayani dua mode: halaman `plan`, `result`, `voices` menerima `render(expert=True/False)`. Peta menu ada di `app.py`.

## Tampilan
- `ui/theme.py`: semua CSS (sidebar hitam, kartu abu-abu, tombol pil hitam) dan ilustrasi SVG. Font Poppins dimuat dari Google Fonts; tanpa internet otomatis memakai font sistem.
- `ui/nav.py`: sidebar, saklar mode, dan `go()` untuk pindah halaman dari tombol.
- `ui/components.py`: grafik (monokrom) dan `card()`. Kartu harus dibuat lewat `c.card()`, bukan `st.container(border=True)`, supaya CSS bisa menyasarnya.

## Halaman
1. **Rencana**: jumlah form per sesi (Cochran) + pengecekan minimum regresi pada total form.
2. **Hasil**: prioritas perbaikan, diagnostik model (R², p, VIF), konsistensi pertanyaan, uji antar sesi (berpasangan, Holm),
   proporsi Bayesian per sesi, simulasi perbaikan (bootstrap, OLS atau ordered logit, tornado).
3. **Segmen & perilaku**: perbandingan kelompok donor, niat vs kedatangan nyata, jarak hari sampai kembali.
4. **Komentar & tren**: tema komentar terbuka, tren dan perbandingan dua periode.
5. **Antrean**: kedatangan Poisson per jam, jumlah loket yang dibutuhkan.
6. **Laporan**: unduh PDF.
7. **Informasi**: contoh Excel dan Google Form (iframe), cara menyiapkan data, indikator, FAQ.
8. **Pengembang**: profil Tim Mainan Data dan dosen pembimbing.

Link iframe, nama tim, anggota (nama, NIM, foto) diatur di bagian bawah `calc/config.py`; foto di `assets/team/`.

## Format data survei
Wajib: `sesi`, `kepuasan`, `niat_kembali`, dan minimal 2 kolom pertanyaan berisi angka 1-5 (nama kolom bebas; kolom bawaan: alur, daftar, tunggu, ramah, tusuk, ruang, makanan).
Opsional (membuka fitur): `tanggal`, `donor_baru` (Baru/Ulang), `usia`, `jenis_kelamin`, `gol_darah`, `komentar`, `kembali_nyata` (0/1), `hari_kembali`.
Baris bermasalah dibuang dan dilaporkan, file tidak ditolak seluruhnya. Contoh data bisa diunduh dari aplikasi.

## Kelola data
Ikon data di rel kanan (tanpa teks, mengambil ruang tetap, tidak melayang) membuka panel **Kelola data** yang bisa dilipat (`ui/data_panel.py`) untuk semua file: hasil survei dan catatan jam kedatangan (unggah, ganti, pakai data contoh, hapus). Halaman lain hanya menampilkan tombol yang membuka panel yang sama.

## Grafik Menu Ahli
Setiap tabel punya grafik pasangannya di `ui/components.py` (forest plot koefisien + VIF, korelasi item-total, box plot sesi, kurva posterior Beta, ROC, ECDF, dumbbell dua periode, kurva tunggu vs loket).
