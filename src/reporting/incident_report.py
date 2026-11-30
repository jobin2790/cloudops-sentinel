
import json
from pathlib import Path


def save_incident(incident, file_path="logs/incidents.jsonl"):

    if not isinstance(incident, dict):
        raise ValueError("Incident must be a dictionary")

    required_fields = [
        "incident_type",
        "cpu_usage",
        "severity",
        "status",
        "timestamp"
    ]

    for field in required_fields:
        if field not in incident:
            raise ValueError(f"Missing incident field: {field}")

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(incident) + "\n")

    return path

