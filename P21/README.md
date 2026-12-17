#18 Vector Data and Embedding (Pertemuan 21)

Langkah-langkah
1. docker compose up -d --build jupyter

2. Cosine Similarity (buat di juypter-kodingannya di materi)
<!-- import math
embedding = {
    "spark":  [0.9, 0.0, 0.0],
    "data":   [0.8, 0.1, 0.0],
    "server": [0.9, 0.0, 0.1],
    "nasi":   [0.0, 0.9, 0.0],
    "goreng": [0.1, 0.8, 0.0],
    "bola":   [0.0, 0.0, 0.9],
    "gol":    [0.0, 0.1, 0.9],
}

def vektor_kalimat(kalimat):
    vektor = [embedding[k] for k in kalimat.split() if k in embedding]
    return [sum(angka) / len(vektor) for angka in zip(*vektor)]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

dokumen = ["spark data server", "nasi goreng", "bola gol", "data spark"]

prompt="data server"
query = vektor_kalimat(prompt)
print(f"Query: {prompt}\n")
for d in dokumen:
    print(f"{cosine(query, vektor_kalimat(d)):.2f}  {d}")
 -->

<!-- output -->
Query: data server

1.00  spark data server
0.12  nasi goreng
0.06  bola gol
1.00  data spark

3. Menggunakan model all-MiniLM-L6-v2 dengan 30.522 token x 384 vector 
<!-- from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

kalimat = "Belajar Apache Spark dan big data"

encoded_input = model.tokenizer(kalimat, return_tensors="pt")
token_ids = encoded_input["input_ids"][0].tolist()
tokens = model.tokenizer.convert_ids_to_tokens(token_ids)

token_vectors = model.encode(kalimat, output_value="token_embeddings")

print(f"Total token terdeteksi : {len(tokens)}")
print(f"Dimensi tiap token     : {token_vectors.shape[1]}\n")
print(f"{'Pos':<4} | {'Token ID':<8} | {'Teks Token':<15} | Cuplikan Vektor (5 nilai awal)")
print("-" * 82)

for idx in range(min(10, len(tokens))):
    t_id = token_ids[idx]
    t_str = tokens[idx]
    vec_preview = [round(float(x), 4) for x in token_vectors[idx][:5]]
    print(f"{idx:02d}   | {t_id:<8} | {t_str:<15} | {vec_preview} ...")
 -->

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
<!-- from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")

dokumen = [
    "Belajar Apache Spark dan big data",
    "Resep nasi goreng kampung pedas",
    "Salah satu komponen pendingin mobil adalah freon"
]

query = "Bagaimana memperbaiki AC mobil?"
vektor_dokumen = model.encode(dokumen)
vektor_query = model.encode(query)

skor_kemiripan = util.cos_sim(vektor_query, vektor_dokumen)[0]

hasil = sorted(
    zip(dokumen, skor_kemiripan.tolist()),
    key=lambda item: item[1],
    reverse=True,
)

print(f"Query: '{query}'\n")
for peringkat, (teks_doc, skor) in enumerate(hasil, start=1):
    print(f"#{peringkat} | Skor: {skor:.4f} | {teks_doc}")
 -->

<!-- output -->
Query: 'Bagaimana memperbaiki AC mobil?'

#1 | Skor: 0.5812 | Salah satu komponen pendingin mobil adalah freon
#2 | Skor: 0.4422 | Resep nasi goreng kampung pedas
#3 | Skor: 0.2632 | Belajar Apache Spark dan big data

# belum dijalankan/dicoba