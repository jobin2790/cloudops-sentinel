
import json

import pytest

from src.reporting.incident_lifecycle import (
    acknowledge_incident,
    resolve_incident,
    get_incident_status,
)


def create_incident(tmp_path):
    incident_id = "test-incident-001"
    incident_file = tmp_path / "incidents.jsonl"

    incident = {
        "incident_id": incident_id,
        "incident_type": "HIGH_CPU_UTILIZATION",
        "cpu_usage": 96,
        "severity": "CRITICAL",
        "status": "DETECTED",
        "timestamp": "2026-12-06T00:00:00+00:00",
    }

    with incident_file.open("w", encoding="utf-8") as file:
        file.write(json.dumps(incident) + "\n")

    return incident_id, incident_file


def test_incident_initial_status_is_detected(tmp_path):
    incident_id, incident_file = create_incident(tmp_path)

    status = get_incident_status(
        incident_id,
        incident_file=incident_file,
        event_file=tmp_path / "events.jsonl",
    )

    assert status == "DETECTED"


def test_incident_status_after_acknowledgement(tmp_path):
    incident_id, incident_file = create_incident(tmp_path)
    event_file = tmp_path / "events.jsonl"

    acknowledge_incident(
        incident_id,
        "Jobin",
        file_path=event_file,
        incident_file=incident_file,
    )

    assert get_incident_status(
        incident_id, incident_file, event_file
    ) == "ACKNOWLEDGED"


def test_incident_status_after_resolution(tmp_path):
    incident_id, incident_file = create_incident(tmp_path)
    event_file = tmp_path / "events.jsonl"

    acknowledge_incident(
        incident_id,
        "Jobin",
        file_path=event_file,
        incident_file=incident_file,
    )

    resolve_incident(
        incident_id,
        "Jobin",
        file_path=event_file,
        incident_file=incident_file,
    )

    assert get_incident_status(
        incident_id, incident_file, event_file
    ) == "RESOLVED"


def test_acknowledge_incident(tmp_path):
    incident_id, incident_file = create_incident(tmp_path)
    event_file = tmp_path / "events.jsonl"

    event = acknowledge_incident(
        incident_id,
        "Jobin",
        "Investigating issue",
        event_file,
        incident_file,
    )

    assert event["incident_id"] == incident_id
    assert event["event_type"] == "ACKNOWLEDGED"
    assert event["actor"] == "Jobin"


def test_resolve_incident(tmp_path):
    incident_id, incident_file = create_incident(tmp_path)
    event_file = tmp_path / "events.jsonl"

    acknowledge_incident(
        incident_id,
        "Jobin",
        "Investigation started",
        event_file,
        incident_file,
    )

    event = resolve_incident(
        incident_id,
        "Jobin",
        "Issue resolved",
        event_file,
        incident_file,
    )

    assert event["incident_id"] == incident_id
    assert event["event_type"] == "RESOLVED"
    assert event["actor"] == "Jobin"
    assert event["note"] == "Issue resolved"


def test_acknowledge_incident_requires_id(tmp_path):
    incident_id, incident_file = create_incident(tmp_path)

    with pytest.raises(ValueError, match="Incident ID"):
        acknowledge_incident(
            "",
            "Jobin",
            incident_file=incident_file,
        )


def test_acknowledge_incident_requires_actor(tmp_path):
    incident_id, incident_file = create_incident(tmp_path)

    with pytest.raises(ValueError, match="Actor"):
        acknowledge_incident(
            incident_id,
            "",
            incident_file=incident_file,
        )


def test_reject_unknown_incident_id(tmp_path):
    incident_id, incident_file = create_incident(tmp_path)

    with pytest.raises(ValueError, match="does not exist"):
        acknowledge_incident(
            "unknown-id",
            "Jobin",
            incident_file=incident_file,
        )


def test_reject_resolving_without_acknowledgement(tmp_path):
    incident_id, incident_file = create_incident(tmp_path)

    with pytest.raises(ValueError, match="Current status is DETECTED"):
        resolve_incident(
            incident_id,
            "Jobin",
            incident_file=incident_file,
            file_path=tmp_path / "events.jsonl",
        )


def test_reject_duplicate_acknowledgement(tmp_path):
    incident_id, incident_file = create_incident(tmp_path)
    event_file = tmp_path / "events.jsonl"

    acknowledge_incident(
        incident_id, "Jobin",
        file_path=event_file,
        incident_file=incident_file,
    )

    with pytest.raises(ValueError, match="Current status is ACKNOWLEDGED"):
        acknowledge_incident(
            incident_id, "Jobin",
            file_path=event_file,
            incident_file=incident_file,
        )


def test_reject_acknowledging_resolved_incident(tmp_path):
    incident_id, incident_file = create_incident(tmp_path)
    event_file = tmp_path / "events.jsonl"

    acknowledge_incident(
        incident_id, "Jobin",
        file_path=event_file,
        incident_file=incident_file,
    )

    resolve_incident(
        incident_id, "Jobin",
        file_path=event_file,
        incident_file=incident_file,
    )

    with pytest.raises(ValueError, match="Current status is RESOLVED"):
        acknowledge_incident(
            incident_id, "Jobin",
            file_path=event_file,
            incident_file=incident_file,
        )


def test_reject_repeated_resolution(tmp_path):
    incident_id, incident_file = create_incident(tmp_path)
    event_file = tmp_path / "events.jsonl"

    acknowledge_incident(
        incident_id, "Jobin",
        file_path=event_file,
        incident_file=incident_file,
    )

    resolve_incident(
        incident_id, "Jobin",
        file_path=event_file,
        incident_file=incident_file,
    )

    with pytest.raises(ValueError, match="Current status is RESOLVED"):
        resolve_incident(
            incident_id, "Jobin",
            file_path=event_file,
            incident_file=incident_file,
        )
