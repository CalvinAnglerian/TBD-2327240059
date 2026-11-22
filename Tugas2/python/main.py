import boto3
from botocore.config import Config

config = Config(connect_timeout=5, read_timeout=5, retries={'max_attempts': 1})

s3 = boto3.client(
    's3',
    endpoint_url='http://192.168.1.6:8333',
    aws_access_key_id='admin',
    aws_secret_access_key='secret',
    config=config
)

response = s3.get_object(Bucket='silver', Key='transaksi.parquet')
with open('transaksi.parquet', 'wb') as f:
    f.write(response['Body'].read())
print("Berhasil!")