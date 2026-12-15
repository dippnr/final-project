import importlib.util
from pathlib import Path

import pytest

pytest.importorskip("airflow")


def test_dag_urutan_task():
    path = Path(__file__).parents[2] / "dags/data_pipeline_dag.py"
    spec = importlib.util.spec_from_file_location("pipeline_dag", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    dag = module.dag
    assert set(dag.task_ids) == {"ingest", "validate", "build", "analyze"}
    assert dag.get_task("validate").upstream_task_ids == {"ingest"}
    assert dag.get_task("analyze").upstream_task_ids == {"build"}