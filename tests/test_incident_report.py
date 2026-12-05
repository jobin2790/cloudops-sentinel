
import json
import pytest

from src.reporting.incident_report import save_incident

def test_save_incident_generates_unique_id(tmp_path):
    file_path = tmp_path / "incidents.jsonl"

    first = sample_incident()
    second = sample_incident()

    save_incident(first, file_path)
    save_incident(second, file_path)

    assert first["incident_id"]
    assert second["incident_id"]
    assert first["incident_id"] != second["incident_id"]


def test_save_incident_preserves_existing_id(tmp_path):
    file_path = tmp_path / "incidents.jsonl"
    incident = sample_incident()
    incident["incident_id"] = "test-incident-001"

    save_incident(incident, file_path)

    record = json.loads(file_path.read_text())

    assert record["incident_id"] == "test-incident-001"
def sample_incident():
    return {
        "incident_type": "HIGH_CPU_UTILIZATION",
        "cpu_usage": 96,
        "threshold": 80,
        "severity": "CRITICAL",
        "status": "DETECTED",
        "timestamp": "2026-12-01T10:00:00+00:00"
    }


def test_save_memory_only_incident(tmp_path):
    file_path = tmp_path / "incidents.jsonl"

    incident = {
        "incident_type": "HIGH_MEMORY_UTILIZATION",
        "memory_usage": 96,
        "threshold": 80,
        "severity": "CRITICAL",
        "status": "DETECTED",
        "timestamp": "2026-12-06T10:00:00+00:00"
    }

    save_incident(incident, file_path)

    record = json.loads(file_path.read_text())

    assert record["memory_usage"] == 96
    assert record["incident_id"]


def test_save_disk_only_incident(tmp_path):
    file_path = tmp_path / "incidents.jsonl"

    incident = {
        "incident_type": "HIGH_DISK_UTILIZATION",
        "disk_usage": 96,
        "threshold": 80,
        "severity": "CRITICAL",
        "status": "DETECTED",
        "timestamp": "2026-12-06T10:00:00+00:00"
    }

    save_incident(incident, file_path)

    record = json.loads(file_path.read_text())

    assert record["disk_usage"] == 96
    assert record["incident_id"]


def test_save_incident_without_resource_metric(tmp_path):
    file_path = tmp_path / "incidents.jsonl"

    incident = {
        "incident_type": "UNKNOWN_INCIDENT",
        "severity": "WARNING",
        "status": "DETECTED",
        "timestamp": "2026-12-06T10:00:00+00:00"
    }

    with pytest.raises(ValueError, match="at least one resource metric"):
        save_incident(incident, file_path)

def test_save_incident(tmp_path):
    file_path = tmp_path / "incidents.jsonl"

    save_incident(sample_incident(), file_path)

    assert file_path.exists()

    record = json.loads(file_path.read_text())

    assert record["severity"] == "CRITICAL"
    assert record["cpu_usage"] == 96


def test_multiple_incidents(tmp_path):
    file_path = tmp_path / "incidents.jsonl"

    save_incident(sample_incident(), file_path)
    save_incident(sample_incident(), file_path)

    records = file_path.read_text().splitlines()

    assert len(records) == 2


def test_invalid_incident(tmp_path):
    file_path = tmp_path / "incidents.jsonl"

    with pytest.raises(ValueError):
        save_incident("invalid", file_path)

