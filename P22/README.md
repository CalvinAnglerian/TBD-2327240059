#19 Data for Artificial Intelligence

-- jupyter/Dockerfile
FROM quay.io/jupyter/minimal-notebook:latest
RUN pip install --no-cache-dir \
feast \
pandas \
pyarrow \
scikit-learn \
scipy \
evidently

-- docker-compose.yaml
networks:
  docker_network:
    driver: bridge
services:
  jupyter:
    build: ./jupyter
    container_name: jupyter
    ports:
      - "8888:8888"
    environment:
      - JUPYTER_ENABLE_LAB=yes
      - JUPYTER_TOKEN=secretsecret
    volumes:
      - ./jupyter:/home/jovyan/work
    networks:
      - docker_network 

Langkah-langkah
1. docker compose up -d --build jupyter

2. Inisialisasi Repositori Feast (di jupyter)
--- !feast init feature_repo

3. Pembuatan data sintetis dan Transformasi Fitur (kodingannya di materis) <!-- letak nya di p19/feature_repo/feature_repo/p19.ipynb -->
<!-- from pathlib import Path
import numpy as np
import pandas as pd

np.random.seed(42)

end_ts = pd.Timestamp.now(tz="UTC").floor("h")
start_ts = end_ts - pd.Timedelta(days=20)
dates = pd.date_range(start=start_ts, end=end_ts, periods=200)

df_raw = pd.DataFrame({
    "user_id": np.random.choice([101, 102, 103, 104, 105], size=200),
    "event_timestamp": dates,
    "amount": np.random.exponential(scale=150000, size=200).round(0),
    "is_failed": np.random.choice([0, 1], size=200, p=[0.85, 0.15]),
}).sort_values(["user_id", "event_timestamp"], kind="mergesort").reset_index(drop=True)

df_raw["avg_amount_3tx"] = (
    df_raw.groupby("user_id")["amount"]
    .transform(lambda x: x.rolling(3, min_periods=1).mean())
    .astype("float32")
)
df_raw["fail_count_3tx"] = (
    df_raw.groupby("user_id")["is_failed"]
    .transform(lambda x: x.rolling(3, min_periods=1).sum())
    .astype("float32")
)

output_path = Path("data/user_features.parquet")
output_path.parent.mkdir(parents=True, exist_ok=True)
df_raw.to_parquet(output_path, index=False)

print("Tersimpan di:", output_path.resolve())
print("Rentang event_timestamp:", df_raw["event_timestamp"].min(), "->", df_raw["event_timestamp"].max())
df_raw.head() -->

4. Definisi Entitas dan Feature View <!-- letak nya di p19/feature_repo/feature_repo/example_repo.py hapus *.py lain bawaan feast init -->
<!-- from datetime import timedelta
from feast import Entity, FeatureView, Field, FileSource
from feast.types import Float32

user = Entity(name="user", join_keys=["user_id"])

user_stats_source = FileSource(
    name="user_stats_source",
    path="data/user_features.parquet",
    timestamp_field="event_timestamp",
)

user_stats_fv = FeatureView(
    name="user_transaction_stats",
    entities=[user],
    ttl=timedelta(days=30),
    schema=[
        Field(name="avg_amount_3tx", dtype=Float32),
        Field(name="fail_count_3tx", dtype=Float32),
    ],
    online=True,
    source=user_stats_source,
)
 -->

5. Registrasi Skema dan Materialisasi ke Online Store
<!--- !feast apply (di letak langkah no 2) -->

6. Mengisi Data ke Online Store
<!-- !feast materialize 2026-11-10T10:00:00 2026-11-30T10:00:01 -->

7. Melihat isi online store
<!-- import sqlite3
import pandas as pd

conn = sqlite3.connect("data/online_store.db")
display(
    pd.read_sql_query(
        "SELECT COUNT(*) AS total_rows FROM feature_repo_user_transaction_stats;",
        conn,
    )
) -->

8. Pengambilan Fitur dari Offline Store dan Online Store
<!-- import time
import pandas as pd
from feast import FeatureStore

store = FeatureStore(repo_path=".")

entity_df = pd.DataFrame({
    "user_id": [101, 102, 103],
    "event_timestamp": [
        pd.Timestamp("2026-01-10 12:00:00", tz="UTC"),
        pd.Timestamp("2026-01-15 12:00:00", tz="UTC"),
        pd.Timestamp("2026-01-20 12:00:00", tz="UTC"),
    ],
    "label_churn": [0, 1, 0],
})

training_data = store.get_historical_features(
    entity_df=entity_df,
    features=[
        "user_transaction_stats:avg_amount_3tx",
        "user_transaction_stats:fail_count_3tx",
    ],
).to_df()

print("=== Offline Store (Training Dataset) ===")
print(training_data)

start = time.perf_counter()
online_features = store.get_online_features(
    features=[
        "user_transaction_stats:avg_amount_3tx",
        "user_transaction_stats:fail_count_3tx",
    ],
    entity_rows=[{"user_id": 101}, {"user_id": 102}],
).to_dict()
latency_ms = (time.perf_counter() - start) * 1000

print(f"\n=== Online Store (Latensi: {latency_ms:.2f} ms) ===")
print(online_features)
 -->

# sdh dijalankan dan berhasil