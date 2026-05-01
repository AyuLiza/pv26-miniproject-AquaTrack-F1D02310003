# AquaTrack - Water Intake Tracker

AquaTrack adalah aplikasi manajemen kesehatan berbasis desktop yang berfungsi untuk mencatat, memantau, dan menganalisis asupan air harian pengguna. Aplikasi ini dirancang untuk memastikan pengguna mencapai target hidrasi optimal melalui antarmuka yang intuitif dan sistem pengingat visual. Dengan memanfaatkan SQLite sebagai penyimpanan data persisten, AquaTrack memungkinkan pengguna untuk meninjau riwayat konsumsi air mereka dari waktu ke waktu secara akurat.

## Identitas Mahasiswa

- Nama: Ayu Liza Putri Wiwaha
- NIM: F1D02310003
- Kelas: Pemrograman Visual D

## Teknologi yang Digunakan

1. Bahasa Pemrograman: Python 3.13.2
2. Framework GUI: PySide6
3. Database: SQLite3
4. Styling: Qt Style Sheets (QSS) melalui file eksternal
5. Arsitektur: Separation of Concerns (SoC)

## Fitur Utama

- Manajemen Log Hidrasi: Pencatatan asupan air dengan detail jumlah (ml), waktu, jenis minuman, suhu, dan catatan tambahan.
- Pengaturan Target Dinamis: Pengguna dapat menyesuaikan target minum harian berdasarkan kebutuhan personal.
- Visualisasi Progres Real-time: Indikator progres menggunakan progress bar dan widget visual khusus untuk memantau status hidrasi.
- Manajemen Data (CRUD): Fitur untuk menambah, melihat, mengubah, dan menghapus entri catatan minum.
- Riwayat Terintegrasi: Penampilan data historis dalam bentuk tabel terstruktur dengan fitur filter berdasarkan tanggal.

## Cara Menjalankan Aplikasi

1. Clone atau unduh repository ini ke komputer Anda.
2. Pastikan Python sudah terinstal di sistem Anda (versi 3.9 atau lebih baru direkomendasikan).
3. Instal library PySide6 melalui terminal atau command prompt dengan perintah:
   pip install PySide6
4. Jalankan aplikasi dengan mengeksekusi file main.py menggunakan perintah:
   python main.py

## Struktur Project

- main.py: Entry point utama untuk menginisialisasi dan menjalankan aplikasi.
- ui/: Berisi modul untuk seluruh komponen antarmuka pengguna (MainWindow, DialogEntri, DialogTarget).
- logic/: Berisi modul WaterController yang menangani logika bisnis dan validasi data.
- database/: Berisi modul database.py untuk manajemen koneksi dan query SQLite.
- styles/: Berisi file style.qss untuk konfigurasi tema dan gaya visual aplikasi secara eksternal.
- assets/: Berisi file ikon yang digunakan dalam aplikasi.
- data/: Folder yang dibuat otomatis untuk menyimpan file database aquatrack.db.
