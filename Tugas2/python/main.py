import boto3
from botocore.config import Config

config = Config(
    connect_timeout=10,
    read_timeout=30,
    retries={'max_attempts': 3},
    s3={'addressing_style': 'path'},
)

s3 = boto3.client(
    's3',
    endpoint_url='http://192.168.1.6:8333',
    aws_access_key_id='admin',
    aws_secret_access_key='secret',
    region_name='us-east-1',
    config=config
)

response = s3.get_object(Bucket='silver', Key='transaksi.parquet')
with open('transaksi.parquet', 'wb') as f:
    f.write(response['Body'].read())
print("Berhasil!")