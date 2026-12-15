from datetime import datetime, timedelta

from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import DAG

from src.monitoring.alerts import notify


def ingest():
    from src.ingestion.ingest import run
    run()


def validate():
    from src.validation.validate import run
    run()


def build():
    from src.modeling.build_warehouse import run
    run()


def analyze():
    from src.analytics.rfm import run
    run()


with DAG(
    dag_id="sales_pipeline",
    start_date=datetime(2026, 12, 1),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 1, "retry_delay": timedelta(seconds=10),
                  "on_failure_callback": notify},
) as dag:
    tasks = [PythonOperator(task_id=f.__name__, python_callable=f)
             for f in (ingest, validate, build, analyze)]
    tasks[0] >> tasks[1] >> tasks[2] >> tasks[3]