
import json
import pytest

from src.reporting.incident_report import save_incident


def sample_incident():
    return {
        "incident_type": "HIGH_CPU_UTILIZATION",
        "cpu_usage": 96,
        "threshold": 80,
        "severity": "CRITICAL",
        "status": "DETECTED",
        "timestamp": "2026-12-01T10:00:00+00:00"
    }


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

