import json
import pytest

from src.reporting.incident_history import (
    get_incident_history,
    analyze_incidents
)


def test_get_incident_history(tmp_path):
    log_file = tmp_path / "incidents.jsonl"

    incidents = [
        {"severity": "WARNING"},
        {"severity": "CRITICAL"}
    ]

    with log_file.open("w", encoding="utf-8") as file:
        for incident in incidents:
            file.write(json.dumps(incident) + "\n")

    result = get_incident_history(log_file)

    assert len(result) == 2
    assert result[0]["severity"] == "WARNING"
    assert result[1]["severity"] == "CRITICAL"


def test_missing_log_file(tmp_path):
    log_file = tmp_path / "missing.jsonl"

    result = get_incident_history(log_file)

    assert result == []


def test_analyze_incidents():
    incidents = [
        {"severity": "WARNING"},
        {"severity": "CRITICAL"},
        {"severity": "WARNING"},
        {"severity": "NORMAL"}
    ]

    result = analyze_incidents(incidents)

    assert result["total_incidents"] == 4
    assert result["warning_incidents"] == 2
    assert result["critical_incidents"] == 1


def test_invalid_json_record(tmp_path):
    log_file = tmp_path / "invalid.jsonl"
    log_file.write_text("{invalid json}\n", encoding="utf-8")

    with pytest.raises(ValueError):
        get_incident_history(log_file)


def test_invalid_incident_list():
    with pytest.raises(ValueError):
        analyze_incidents("invalid")


def test_invalid_incident_item():
    with pytest.raises(ValueError):
        analyze_incidents(["invalid"])