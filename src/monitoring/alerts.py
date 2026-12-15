import json
import os
import urllib.request
from datetime import datetime

from src.ingestion.ingest import ROOT


def notify(context: dict) -> None:
    task = context["task_instance"].task_id
    message = (f"{datetime.now().isoformat()} GAGAL task={task} "
               f"run={context.get('run_id')} error={context.get('exception')}")
    log_file = ROOT / "logs/alerts.log"
    log_file.parent.mkdir(exist_ok=True)
    with log_file.open("a", encoding="utf-8") as f:
        f.write(message + "\n")

    url = os.getenv("ALERT_WEBHOOK_URL")
    if url:
        key = "content" if "discord" in url else "text"
        request = urllib.request.Request(
            url, data=json.dumps({key: message[:1900]}).encode(),
            headers={"Content-Type": "application/json", "User-Agent": "airflow-alert"})
        urllib.request.urlopen(request, timeout=10)