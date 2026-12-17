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
<!-- import numpy as np
import pandas as pd

rng = np.random.default_rng(10)
n = 500_000

df = pd.DataFrame({
    "order_id": range(1, n + 1),
    "city": rng.choice(["Jakarta", "Bandung", "Surabaya", "Medan", "Palembang"], size=n),
    "category": rng.choice(["Elektronik", "Fashion", "Makanan", "Buku"], size=n),
    "price": rng.integers(15_000, 5_000_000, size=n),
    "note": rng.choice(["pesanan reguler", "promo akhir bulan", "pengiriman instan"], size=n)
})

df.to_csv("sales_row.csv")
df.to_parquet("sales_col.parquet", compression="None", use_dictionary=False)

print("Data sintetis telah tersimpan") 
-->

3. Row Storage vs. Columnar Storage 
<!-- import os, time
import pandas as pd

df = pd.read_csv("sales_row.csv")

csv_mb = os.path.getsize("sales_row.csv") / (1024 ** 2)
pq_mb = os.path.getsize("sales_col.parquet") / (1024 ** 2)
print(f"Ukuran CSV     : {csv_mb:.2f} MB")
print(f"Ukuran Parquet : {pq_mb:.2f} MB")

t0 = time.perf_counter()
_ = pd.read_csv("sales_row.csv", usecols=["city", "price"])
print(f"Baca 2 kolom dari CSV     : {time.perf_counter() - t0:.4f} detik")

t0 = time.perf_counter()
_ = pd.read_parquet("sales_col.parquet", columns=["city", "price"])
print(f"Baca 2 kolom dari Parquet : {time.perf_counter() - t0:.4f} detik") 
-->
<!-- output: -->
Ukuran CSV     : 26.16 MB
Ukuran Parquet : 27.92 MB
Baca 2 kolom dari CSV     : 0.0664 detik
Baca 2 kolom dari Parquet : 0.0169 detik

4. Dictionary Encoding
Kolom city hanya punya 5 nilai unik yang berulang ratusan ribu kali. *Dictionary encoding* mengganti teks berulang tersebut dengan angka pendek (0, 1, 2, ...) agar lebih hemat.
<!-- import os
import pyarrow.parquet as pq

table = pq.read_table("sales_col.parquet")

pq.write_table(table, "dict_aktif.parquet", compression="NONE", use_dictionary=True)

mb = os.path.getsize("dict_aktif.parquet") / (1024 ** 2)
print(f"dict_aktif.parquet -> {mb:.2f} MB")
 -->
<!-- output: -->
dict_aktif.parquet -> 8.57 MB

5. Snappy vs Gzip
<!-- import os, time
import pyarrow.parquet as pq

table = pq.read_table("sales_col.parquet")

for codec in ["snappy", "gzip"]:
    fname = f"sales_{codec}.parquet"

    t0 = time.perf_counter()
    pq.write_table(table, fname, compression=codec)
    w_time = time.perf_counter() - t0

    t0 = time.perf_counter()
    _ = pq.read_table(fname)
    r_time = time.perf_counter() - t0

    mb = os.path.getsize(fname) / (1024 ** 2)
    print(f"{codec.upper():6s} | Ukuran: {mb:5.2f} MB | Tulis: {w_time:.4f}s | Baca: {r_time:.4f}s")
     -->
<!-- output -->
SNAPPY | Ukuran:  5.26 MB | Tulis: 0.2635s | Baca: 0.0426s
GZIP   | Ukuran:  3.37 MB | Tulis: 8.5508s | Baca: 0.0832s

# belum dijalankan/dicoba