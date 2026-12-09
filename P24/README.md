#20 Lambda and Kappa Architectures (Pertemuan 24)

Langkah-langkah
1. docker compose up -d --build seaweedfs kafka app

2. docker exec -it app python3 app/producer.py

3. docker exec -it app python3 app/consumer.py

4. docker exec -it app python3 app/consumer2.py