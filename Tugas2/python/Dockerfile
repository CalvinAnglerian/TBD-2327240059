
FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir \
    boto3 \
    cassandra-driver \
    pandas \
    pyarrow

CMD ["tail", "-f", "/dev/null"]
