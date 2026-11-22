import os
from cassandra.cluster import Cluster

# ==========================================
# 1. KONFIGURASI CASSANDRA
# ==========================================

CONTACT_POINTS = [
    v.strip()
    for v in os.getenv(
        "CASSANDRA_CONTACT_POINTS",
        "192.168.1.15,192.168.1.17"
    ).split(",")
    if v.strip()
]

PORT = int(os.getenv("CASSANDRA_PORT", "9042"))

KEYSPACE = "company_sales"
TABLE = "transaksi_by_month"


# ==========================================
# 2. MEMBACA SELURUH DATA TRANSAKSI
# ==========================================

def main():

    cluster = None
    session = None

    try:
        print("[INFO] Menghubungkan ke Cassandra...")
        print(f"[INFO] Contact points: {CONTACT_POINTS}:{PORT}")

        cluster = Cluster(CONTACT_POINTS, port=PORT)
        session = cluster.connect(KEYSPACE)

        print(f"[OK] Terhubung ke keyspace {KEYSPACE}")

        # Ambil seluruh nilai partisi bulan yang tersedia.
        # Tabel Cassandra dipartisi berdasarkan kolom 'bulan',
        # jadi data dibaca per bulan agar sesuai desain tabel.
        month_rows = session.execute(
            f"SELECT DISTINCT bulan FROM {TABLE}"
        )

        months = sorted(
            row.bulan for row in month_rows if row.bulan is not None
        )

        if not months:
            print("[INFO] Belum ada data transaksi di Cassandra.")
            return

        query = f"""
            SELECT
                bulan,
                tanggal,
                id_transaksi,
                departemen,
                kategori,
                total_penjualan,
                status_pembayaran,
                qc_passed,
                keterangan
            FROM {TABLE}
            WHERE bulan = %s
        """

        grand_total = 0
        total_rows = 0

        for month in months:
            rows = list(session.execute(query, (month,)))

            print(f"\nTRANSAKSI BULAN {month}")
            print("-" * 120)

            for row in rows:
                amount = float(row.total_penjualan or 0)
                grand_total += amount
                total_rows += 1

                print(
                    f"{row.tanggal} | "
                    f"{row.id_transaksi} | "
                    f"{row.departemen} | "
                    f"{row.kategori} | "
                    f"Rp{amount:,.0f} | "
                    f"{row.status_pembayaran} | "
                    f"QC: {row.qc_passed} | "
                    f"{row.keterangan}"
                )

        print("\n" + "=" * 120)
        print("RINGKASAN SELURUH TRANSAKSI")
        print("=" * 120)
        print(f"Jumlah bulan tersedia       : {len(months)}")
        print(f"Jumlah transaksi ditampilkan: {total_rows}")
        print(f"Total nilai penjualan       : Rp{grand_total:,.0f}")
        print("=" * 120)

    except Exception as exc:
        print(
            f"\n[ERROR] Consumer gagal dijalankan: "
            f"{type(exc).__name__}: {exc}"
        )
        raise

    finally:
        if session is not None:
            session.shutdown()

        if cluster is not None:
            cluster.shutdown()


if __name__ == "__main__":
    main()
