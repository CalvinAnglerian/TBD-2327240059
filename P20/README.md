#17 Data Storage Formats and Compression (Pertemuan 20)

# Struktur folder
├── jupyter
│   ├── Dockerfile
│   ├── p17
│   │   ├── sales_row.csv
│   │   ├── sales_col.parquet
│   │   ├── *.ipynb
├── docker-compose.yaml

# langkah-langkah
1. docker compose up -d --build jupyter

2. Membuat data sintetis (di jupyter - codenya dimateri)

3. Row Storage vs. Columnar Storage 
<!-- output: -->
Ukuran CSV     : 26.16 MB
Ukuran Parquet : 27.92 MB
Baca 2 kolom dari CSV     : 0.0664 detik
Baca 2 kolom dari Parquet : 0.0169 detik

4. Dictionary Encoding
Kolom city hanya punya 5 nilai unik yang berulang ratusan ribu kali. *Dictionary encoding* mengganti teks berulang tersebut dengan angka pendek (0, 1, 2, ...) agar lebih hemat.
<!-- output: -->
dict_aktif.parquet -> 8.57 MB

5. Snappy vs Gzip
<!-- output -->
SNAPPY | Ukuran:  5.26 MB | Tulis: 0.2635s | Baca: 0.0426s
GZIP   | Ukuran:  3.37 MB | Tulis: 8.5508s | Baca: 0.0832s

# belum dijalankan/dicoba