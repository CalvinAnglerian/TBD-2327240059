#25 Data Pipeline 

# from datetime import datetime
# import os
# import tempfile

# import pandas as pd
# import boto3

# from airflow import DAG
# from airflow.operators.bash import BashOperator
# from airflow.operators.python import PythonOperator


# # Fungsi ingestion CSV ke SeaweedFS dalam format Parquet
# def ingestion_sales_to_datalake():

#     # Lokasi file CSV
#     csv_path = "C:\Users\user602\Documents\Github\TBD-2327240059\P25\python\p21\sales.csv"

#     # Membaca data CSV
#     df = pd.read_csv(csv_path)

#     print(f"Jumlah data sales: {len(df)}")
#     print(df.head())

#     # Mengubah CSV menjadi Parquet
#     with tempfile.TemporaryDirectory() as temp_dir:

#         parquet_path = os.path.join(temp_dir, "sales.parquet")

#         df.to_parquet(
#             parquet_path,
#             index=False,
#             engine="pyarrow"
#         )

#         # Upload Parquet ke SeaweedFS
#         s3.upload_file(
#             parquet_path,
#             "bronze",
#             "sales/sales.parquet"
#         )

#     print("Ingestion berhasil!")
#     print("File sales.parquet berhasil disimpan ke SeaweedFS.")


# with DAG(
#     dag_id='dag',
#     start_date=datetime(2025, 1, 1),
#     schedule=None,
#     catchup=False
# ) as dag:

#     # Task 1: Ingestion data CSV ke SeaweedFS dalam format Parquet
#     t1 = PythonOperator(task_id='ingestion', python_callable=ingestion_sales_to_datalake)

#     # Task 2a: Olah data A
#     t2 = BashOperator(
#         task_id='olah_a',
#         bash_command='echo "2a. Olah A" && sleep 3'
#     )

#     # Task 2b: Olah data B
#     t3 = BashOperator(
#         task_id='olah_b',
#         bash_command='echo "2b. Olah B" && sleep 3'
#     )

#     # Task 3: Selesai
#     t4 = BashOperator(
#         task_id='simpan',
#         bash_command='echo "3. Selesai!"'
#     )

#     # Alur dependency
#     t1 >> t2 >> t3 >> t4
