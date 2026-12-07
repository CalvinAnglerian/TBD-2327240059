# Definisi Entitas dan Feature View
from datetime import timedelta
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