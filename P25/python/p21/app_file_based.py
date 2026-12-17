#22 Data Orchestration (Pertemuan 26)

from datetime import datetime
import boto3

from botocore.exceptions import ClientError

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.sensors.filesystem import FileSensor


# Fungsi ingestion sales.csv ke SeaweedFS
def ingestion_sales():

    # Lokasi file sales.csv di container Airflow
    file_path = "/opt/airflow/dags/sales.csv"

    # Koneksi ke SeaweedFS
    s3 = boto3.client(
        "s3",
        endpoint_url="http://seaweedfs:8333",
        aws_access_key_id="admin",
        aws_secret_access_key="secret",
        region_name="us-east-1"
    )

    # Membuat bucket bronze jika belum tersedia
    buckets = s3.list_buckets()

    bucket_names = [
        bucket["Name"] for bucket in buckets["Buckets"]
    ]

    if "bronze" not in bucket_names:
        s3.create_bucket(Bucket="bronze")
        print("Bucket bronze berhasil dibuat!")

    # Upload file ke bucket bronze dengan prefix laporan
    s3.upload_file(
        file_path,
        "bronze",
        "laporan/sales.csv"
    )

    print("Ingestion berhasil!")
    print("File tersimpan di bronze/laporan/sales.csv")


with DAG(
    dag_id="app_file_based",
    start_date=datetime(2026, 1, 1),
    schedule="* * * * *",
    catchup=False,
    max_active_runs=1,
) as dag:

    # Task 1: Menunggu file sales.csv tersedia
    t1 = FileSensor(
        task_id="cek_file_sales",
        filepath="sales.csv",
        fs_conn_id="fs_default",
        poke_interval=10,
        timeout=300,
        mode="reschedule"
    )

    # Task 2: Ingestion file ke SeaweedFS
    t2 = PythonOperator(
        task_id="ambil_data",
        python_callable=ingestion_sales
    )

    # Task 3: Olah A
    t3 = BashOperator(
        task_id="olah_a",
        bash_command='echo "2a. Olah A" && sleep 3'
    )

    # Task 4: Olah B
    t4 = BashOperator(
        task_id="olah_b",
        bash_command='echo "2b. Olah B" && sleep 3'
    )

    # Task 5: Simpan
    t5 = BashOperator(
        task_id="simpan",
        bash_command='echo "3. Selesai!"'
    )

    # Alur dependency
    t1 >> t2 >> t3 >> t4 >> t5
