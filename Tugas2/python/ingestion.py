import os
import time
from decimal import Decimal

import pandas as pd

from cassandra.cluster import Cluster
from cassandra.concurrent import execute_concurrent_with_args


# ==========================================
# 1. KONFIGURASI FILE PARQUET LOKAL
# ==========================================

# File transaksi.parquet berada satu folder dengan ingestion.py
PARQUET_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "transaksi.parquet"
)


# ==========================================
# 2. KONFIGURASI CASSANDRA (PC 3 DAN PC 4)
# ==========================================

CONTACT_POINTS = [
    v.strip()
    for v in os.getenv(
        "CASSANDRA_CONTACT_POINTS",
        "192.168.1.15,192.168.1.17"
    ).split(",")
    if v.strip()
]

CASSANDRA_PORT = int(os.getenv("CASSANDRA_PORT", "9042"))

KEYSPACE = "company_sales"
TABLE = "transaksi_by_month"


# ==========================================
# 3. MEMBACA FILE PARQUET DARI FOLDER PYTHON
# ==========================================

def load_parquet_from_folder():

    print("\n[INFO] Membaca data dari folder Python...")
    print(f"[INFO] Lokasi file: {PARQUET_FILE}")

    if not os.path.isfile(PARQUET_FILE):
        raise FileNotFoundError(
            f"File tidak ditemukan: {PARQUET_FILE}. "
            "Pastikan transaksi.parquet berada satu folder "
            "dengan ingestion.py."
        )

    df = pd.read_parquet(
        PARQUET_FILE,
        engine="pyarrow"
    )

    print("[OK] File Parquet berhasil dibaca: transaksi.parquet")
    print(f"[INFO] Ukuran data: {len(df)} baris")

    return df


# ==========================================
# 5. VALIDASI DAN PERSIAPAN DATA
# ==========================================

def prepare_dataset(df):

    required_columns = {
        "id_transaksi",
        "tanggal",
        "departemen",
        "kategori",
        "total_penjualan",
        "status_pembayaran",
        "qc_passed",
        "keterangan"
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(
            f"Kolom dataset tidak lengkap: {sorted(missing)}"
        )

    df = df.copy()

    # Menghapus data yang tidak memiliki ID atau tanggal
    df = df.dropna(
        subset=["id_transaksi", "tanggal"]
    )

    # Mengubah tipe data ID transaksi
    df["id_transaksi"] = df["id_transaksi"].astype(str)

    # Mengubah tanggal menjadi tipe date
    df["tanggal"] = pd.to_datetime(
        df["tanggal"],
        errors="raise"
    ).dt.date

    # Mengubah total penjualan menjadi numerik
    df["total_penjualan"] = pd.to_numeric(
        df["total_penjualan"],
        errors="raise"
    )

    # Memastikan total penjualan tidak kosong
    df = df.dropna(
        subset=["total_penjualan"]
    )

    # Memastikan kolom QC berupa boolean
    def convert_boolean(value):

        if isinstance(value, bool):
            return value

        if str(value).strip().lower() in ("true", "1", "yes"):
            return True

        if str(value).strip().lower() in ("false", "0", "no"):
            return False

        raise ValueError(
            f"Nilai qc_passed tidak valid: {value}"
        )

    df["qc_passed"] = df["qc_passed"].apply(convert_boolean)

    # Menghapus transaksi dengan ID duplikat
    df = df.drop_duplicates(
        subset=["id_transaksi"]
    )

    # Mengubah nilai kosong pada kolom teks opsional
    for column in [
        "departemen",
        "kategori",
        "status_pembayaran",
        "keterangan"
    ]:

        df[column] = df[column].where(
            df[column].notna(),
            None
        )

    # Membuat kolom bulan dari tanggal transaksi
    df["bulan"] = pd.to_datetime(
        df["tanggal"].astype(str)
    ).dt.strftime("%Y-%m")

    print("\n[OK] Validasi dan persiapan data selesai.")
    print(f"[INFO] Total transaksi siap di-ingest: {len(df)}")

    return df


# ==========================================
# 6. KONEKSI KE CLUSTER CASSANDRA
# ==========================================

def connect_cassandra():

    last_error = None

    for attempt in range(1, 31):

        cluster = None

        try:

            cluster = Cluster(
                CONTACT_POINTS,
                port=CASSANDRA_PORT
            )

            session = cluster.connect()

            print(
                f"[OK] Terhubung ke Cassandra: {CONTACT_POINTS}"
            )

            return cluster, session

        except Exception as exc:

            last_error = exc

            if cluster:
                cluster.shutdown()

            print(
                f"[WAIT] Cassandra belum siap "
                f"({attempt}/30): {exc}"
            )

            if attempt < 30:
                time.sleep(10)

    raise RuntimeError(
        f"Gagal terhubung ke Cassandra: {last_error}"
    )


# ==========================================
# 7. MEMBUAT KEYSPACE DAN TABEL
# ==========================================

def create_schema(session):

    session.execute(f"""
        CREATE KEYSPACE IF NOT EXISTS {KEYSPACE}
        WITH replication = {{
            'class': 'NetworkTopologyStrategy',
            'dc1': 2
        }}
    """)

    # Memastikan replication factor menjadi 2
    session.execute(f"""
        ALTER KEYSPACE {KEYSPACE}
        WITH replication = {{
            'class': 'NetworkTopologyStrategy',
            'dc1': 2
        }}
    """)

    session.set_keyspace(KEYSPACE)

    session.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABLE} (

            bulan text,
            tanggal date,
            id_transaksi text,

            departemen text,
            kategori text,
            total_penjualan decimal,
            status_pembayaran text,
            qc_passed boolean,
            keterangan text,

            PRIMARY KEY (
                (bulan),
                tanggal,
                id_transaksi
            )

        ) WITH CLUSTERING ORDER BY (
            tanggal DESC,
            id_transaksi ASC
        )
    """)

    print("\n[OK] Keyspace dan tabel Cassandra siap.")
    print("[OK] Replication Factor: 2")


# ==========================================
# 8. INGESTION DATA KE CASSANDRA
# ==========================================

def ingest_cassandra(session, df):

    prepared = session.prepare(f"""
        INSERT INTO {KEYSPACE}.{TABLE} (
            bulan,
            tanggal,
            id_transaksi,
            departemen,
            kategori,
            total_penjualan,
            status_pembayaran,
            qc_passed,
            keterangan
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """)

    parameters = []

    # Menyiapkan seluruh parameter transaksi
    for row in df.itertuples(index=False):

        parameters.append((
            row.bulan,
            row.tanggal,
            row.id_transaksi,
            row.departemen,
            row.kategori,
            Decimal(str(row.total_penjualan)),
            row.status_pembayaran,
            row.qc_passed,
            row.keterangan
        ))

    print("\n[INFO] Mengirim data ke Cassandra...")
    print(f"[INFO] Total data: {len(parameters)} transaksi")

    # Mengirim beberapa transaksi secara bersamaan
    results = execute_concurrent_with_args(
        session,
        prepared,
        parameters,
        concurrency=20,
        raise_on_first_error=False
    )

    success = sum(
        1 for succeeded, result in results if succeeded
    )

    failed_items = [
        (index, parameters[index], result)
        for index, (succeeded, result) in enumerate(results)
        if not succeeded
    ]

    failed = len(failed_items)

    print("\n========== HASIL INGESTION ==========")
    print(f"[OK] Berhasil: {success} transaksi")
    print(f"[INFO] Gagal: {failed} transaksi")
    print("=====================================")

    # Tampilkan beberapa penyebab kegagalan agar mudah dianalisis
    if failed_items:
        print("\n[DETAIL] Contoh transaksi yang gagal:")
        for index, parameter, error in failed_items[:10]:
            print(
                f"- Baris ke-{index + 1}, "
                f"id_transaksi={parameter[2]!r}: "
                f"{type(error).__name__}: {error}"
            )

        if failed > 10:
            print(
                f"[INFO] Masih ada {failed - 10} kegagalan "
                "lain yang tidak ditampilkan."
            )

        raise RuntimeError(
            f"Ada {failed} transaksi yang gagal dimasukkan. "
            "Lihat detail error di atas."
        )


# ==========================================
# 9. PROGRAM UTAMA
# ==========================================

def main():

    total_start = time.time()

    print("=" * 55)
    print(" INGESTION SILVER DATA LAKE KE CASSANDRA ")
    print("=" * 55)

    # A. Membaca file Parquet dari folder Python
    start = time.time()

    df = load_parquet_from_folder()

    print(
        f"[WAKTU] Membaca Parquet lokal: {time.time() - start:.2f} detik"
    )

    # B. Validasi data transaksi
    start = time.time()

    df = prepare_dataset(df)

    print(
        f"[WAKTU] Persiapan data: {time.time() - start:.2f} detik"
    )

    # D. Menghubungkan ke Cassandra
    start = time.time()

    cluster, session = connect_cassandra()

    print(
        f"[WAKTU] Koneksi Cassandra: {time.time() - start:.2f} detik"
    )

    try:

        # E. Membuat struktur database
        start = time.time()

        create_schema(session)

        print(
            f"[WAKTU] Membuat schema: {time.time() - start:.2f} detik"
        )

        # F. Memasukkan data ke Cassandra
        start = time.time()

        ingest_cassandra(session, df)

        print(
            f"[WAKTU] Ingestion: {time.time() - start:.2f} detik"
        )

    finally:

        session.shutdown()
        cluster.shutdown()

    print("\n" + "=" * 55)
    print("[SELESAI] INGESTION BERHASIL")
    print(
        f"[TOTAL] Waktu keseluruhan: "
        f"{time.time() - total_start:.2f} detik"
    )
    print("=" * 55)


if __name__ == "__main__":
    main()
