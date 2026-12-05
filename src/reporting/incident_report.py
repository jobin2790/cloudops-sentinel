
import json
import uuid
from pathlib import Path


def save_incident(incident, file_path="logs/incidents.jsonl"):
    if not isinstance(incident, dict):
        raise ValueError("Incident must be a dictionary")

    required_fields = [
        "incident_type",
        "severity",
        "status",
        "timestamp"
    ]

    for field in required_fields:
        if field not in incident:
            raise ValueError(f"Missing incident field: {field}")

    metric_fields = [
        "cpu_usage",
        "memory_usage",
        "disk_usage"
    ]

    if not any(field in incident for field in metric_fields):
        raise ValueError(
            "Incident must contain at least one resource metric: "
            "cpu_usage, memory_usage, or disk_usage"
        )

    if not incident.get("incident_id"):
        incident["incident_id"] = str(uuid.uuid4())

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(incident) + "\n")

    return path
