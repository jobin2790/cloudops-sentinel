
import json
from pathlib import Path
from datetime import datetime, timezone


def _incident_exists(incident_id, incident_file):
    path = Path(incident_file)

    if not path.exists():
        return False

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue

            incident = json.loads(line)

            if incident.get("incident_id") == incident_id:
                return True

    return False


def get_incident_status(
    incident_id,
    incident_file="logs/incidents.jsonl",
    event_file="logs/incident_events.jsonl"
):
    """Return the latest lifecycle status of an incident."""

    if not isinstance(incident_id, str) or not incident_id.strip():
        raise ValueError("Incident ID must not be empty.")

    if not _incident_exists(incident_id, incident_file):
        raise ValueError("Incident ID does not exist.")

    path = Path(event_file)

    if not path.exists():
        return "DETECTED"

    latest_status = "DETECTED"

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue

            event = json.loads(line)

            if event.get("incident_id") == incident_id:
                event_type = event.get("event_type")

                if event_type == "ACKNOWLEDGED":
                    latest_status = "ACKNOWLEDGED"

                elif event_type == "RESOLVED":
                    latest_status = "RESOLVED"

    return latest_status


def _record_event(
    incident_id,
    event_type,
    actor,
    note,
    file_path,
    incident_file
):
    if not isinstance(incident_id, str) or not incident_id.strip():
        raise ValueError("Incident ID must not be empty.")

    if not isinstance(actor, str) or not actor.strip():
        raise ValueError("Actor must not be empty.")

    if not isinstance(note, str):
        raise ValueError("Note must be a string.")

    current_status = get_incident_status(
        incident_id,
        incident_file=incident_file,
        event_file=file_path
    )

    allowed_transitions = {
        "ACKNOWLEDGED": "DETECTED",
        "RESOLVED": "ACKNOWLEDGED"
    }

    required_status = allowed_transitions[event_type]

    if current_status != required_status:
        raise ValueError(
            f"Cannot mark incident as {event_type}. "
            f"Current status is {current_status}."
        )

    event = {
        "incident_id": incident_id,
        "event_type": event_type,
        "actor": actor,
        "note": note,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(event) + "\n")

    return event


def acknowledge_incident(
    incident_id,
    actor,
    note="",
    file_path="logs/incident_events.jsonl",
    incident_file="logs/incidents.jsonl"
):
    return _record_event(
        incident_id,
        "ACKNOWLEDGED",
        actor,
        note,
        file_path,
        incident_file
    )


def resolve_incident(
    incident_id,
    actor,
    note="",
    file_path="logs/incident_events.jsonl",
    incident_file="logs/incidents.jsonl"
):
    return _record_event(
        incident_id,
        "RESOLVED",
        actor,
        note,
        file_path,
        incident_file
    )
