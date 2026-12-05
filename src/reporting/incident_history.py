
import json

from pathlib import Path
from src.reporting.incident_lifecycle import get_incident_status


def get_incident_history(
    file_path="logs/incidents.jsonl",
    event_file="logs/incident_events.jsonl"
):
    path = Path(file_path)

    if not path.exists():
        return []

    incidents = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                incident = json.loads(line)

                if not isinstance(incident, dict):
                    raise ValueError("Incident record must be a dictionary")

                # Update lifecycle status for incidents with unique IDs.
                incident_id = incident.get("incident_id")

                if incident_id:
                    incident["status"] = get_incident_status(
                        incident_id,
                        incident_file=file_path,
                        event_file=event_file
                    )

                incidents.append(incident)

            except (json.JSONDecodeError, ValueError) as error:
                raise ValueError(
                    f"Invalid incident record at line {line_number}: {error}"
                ) from error

    return incidents


def analyze_incidents(incidents):
    if not isinstance(incidents, list):
        raise ValueError("Incidents must be a list")

    warning_count = 0
    critical_count = 0

    for incident in incidents:
        if not isinstance(incident, dict):
            raise ValueError("Each incident must be a dictionary")

        severity = incident.get("severity")

        if severity == "WARNING":
            warning_count += 1
        elif severity == "CRITICAL":
            critical_count += 1

    return {
        "total_incidents": len(incidents),
        "warning_incidents": warning_count,
        "critical_incidents": critical_count
    }


def filter_incidents(incidents, severity=None, source=None):
    if not isinstance(incidents, list):
        raise ValueError("Incidents must be a list")

    for incident in incidents:
        if not isinstance(incident, dict):
            raise ValueError("Each incident must be a dictionary")

    if severity is not None:
        severity = severity.upper()

        if severity not in ["WARNING", "CRITICAL"]:
            raise ValueError("Severity must be WARNING or CRITICAL")

    if source is not None:
        source = source.upper()

        if source not in ["LOCAL_SYSTEM", "AWS_CLOUDWATCH"]:
            raise ValueError(
                "Source must be LOCAL_SYSTEM or AWS_CLOUDWATCH"
            )

    filtered = []

    for incident in incidents:
        incident_severity = incident.get("severity")
        incident_source = incident.get("source", "LOCAL_SYSTEM")

        severity_matches = (
            severity is None or incident_severity == severity
        )

        source_matches = (
            source is None or incident_source == source
        )

        if severity_matches and source_matches:
            filtered.append(incident)

    return filtered
