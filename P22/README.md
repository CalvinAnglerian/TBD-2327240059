
Langkah-langkah
1. docker compose up -d --build jupyter

2. Inisialisasi Repositori Feast (di jupyter)
--- !feast init feature_repo

3. Pembuatan data sintetis dan Transformasi Fitur (kodingannya di materis)
<!-- letak nya di p19/feature_repo/feature_repo/p19.ipynb -->

4. Definisi Entitas dan Feature View
<!-- letak nya di p19/feature_repo/feature_repo/example_repo.py hapus *.py lain bawaan feast init -->

5. Registrasi Skema dan Materialisasi ke Online Store
--- !feast apply --- di letak langkah no 2

6. Mengisi Data ke Online Store
--- !feast materialize 2026-11-10T10:00:00 2026-11-30T10:00:01

7. Melihat isi online store

8. Pengambilan Fitur dari Offline Store dan Online Store

# sdh dijalankan dan berhasil