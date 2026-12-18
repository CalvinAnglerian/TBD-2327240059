#21 Data Pipeline

docker compose up -d

docker exec airflow cat /opt/airflow/standalone_admin_password.txt (dpt in pw)

cara lain (msk container):
<!-- C:\Users\user602\Documents\Github\TBD-2327240059\P25>docker exec -it airflow bash -->

<!-- airflow@693e38669d2c:/opt/airflow$ ls -->
airflow-webserver.pid  airflow.cfg  airflow.db  dags  logs  standalone_admin_password.txt  webserver_config.py

<!-- airflow@693e38669d2c:/opt/airflow$ cat standalone_admin_password.txt -->
enwYQEacKzzkMyvUairflow@693e38669d2c:/opt/airflow$ 

dan

#21 Data Orchestration
<!-- dag_time_based.py, app_file_based.py -->