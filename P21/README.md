#18 Vector Data and Embedding (Pertemuan 21)

Langkah-langkah
1. docker compose up -d --build jupyter

2. Cosine Similarity (buat di juypter-kodingannya di materi)
<!-- output -->
Query: data server

1.00  spark data server
0.12  nasi goreng
0.06  bola gol
1.00  data spark

3. Menggunakan model all-MiniLM-L6-v2 dengan 30.522 token x 384 vector 
<!-- output -->
Total token terdeteksi : 9
Dimensi tiap token     : 384

 ID       | Teks Token      | Cuplikan Vektor (5 nilai awal)
----------------------------------------------------------------------------
 101      | [CLS]           | [0.0185, 0.1545, -0.0749, 0.1713, 0.1166] ...
 20252    | bela            | [-0.0599, 0.7365, -0.3114, -0.1204, -0.6632] ...
 16084    | ##jar           | [-0.3052, 0.2478, -0.2635, 0.1876, 0.3356] ...
 15895    | apache          | [-0.4188, -0.2155, -0.2159, -0.1005, -0.3161] ...
 12125    | spark           | [-0.1217, 0.0184, 0.246, -0.1582, 0.3344] ...
 4907     | dan             | [-0.4291, 0.9206, -0.1068, -0.3141, -0.5195] ...
 2502     | big             | [-0.2051, 0.8123, 0.0834, -0.1864, -0.2537] ...
 2951     | data            | [0.3412, 0.0306, -0.1196, -0.242, -0.4841] ...
 102      | [SEP]           | [-0.1886, -0.6121, -0.6658, -0.1806, -0.3523] ...


4. Case pencarian dengan embedding all-MiniLM-L6-v2
<!-- output -->
Query: 'Bagaimana memperbaiki AC mobil?'

#1 | Skor: 0.5812 | Salah satu komponen pendingin mobil adalah freon
#2 | Skor: 0.4422 | Resep nasi goreng kampung pedas
#3 | Skor: 0.2632 | Belajar Apache Spark dan big data

# belum dijalankan/dicoba