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

from src.reporting.incident_history import filter_incidents


def test_filter_critical_incidents():
    incidents = [
        {"severity": "WARNING"},
        {"severity": "CRITICAL"},
        {"severity": "CRITICAL"}
    ]

    result = filter_incidents(incidents, severity="CRITICAL")

    assert len(result) == 2
    assert all(item["severity"] == "CRITICAL" for item in result)


def test_filter_warning_incidents():
    incidents = [
        {"severity": "WARNING"},
        {"severity": "CRITICAL"},
        {"severity": "WARNING"}
    ]

    result = filter_incidents(incidents, severity="WARNING")

    assert len(result) == 2


def test_filter_by_source():
    incidents = [
        {"severity": "WARNING", "source": "AWS_CLOUDWATCH"},
        {"severity": "CRITICAL"},
        {"severity": "WARNING", "source": "AWS_CLOUDWATCH"}
    ]

    result = filter_incidents(incidents, source="AWS_CLOUDWATCH")

    assert len(result) == 2


def test_filter_by_severity_and_source():
    incidents = [
        {"severity": "WARNING", "source": "AWS_CLOUDWATCH"},
        {"severity": "CRITICAL", "source": "AWS_CLOUDWATCH"},
        {"severity": "CRITICAL"}
    ]

    result = filter_incidents(
        incidents,
        severity="CRITICAL",
        source="AWS_CLOUDWATCH"
    )

    assert len(result) == 1


def test_filter_invalid_severity():
    with pytest.raises(ValueError):
        filter_incidents([], severity="NORMAL")


def test_filter_invalid_source():
    with pytest.raises(ValueError):
        filter_incidents([], source="UNKNOWN")


def test_filter_invalid_incident_item():
    with pytest.raises(ValueError):
        filter_incidents(["invalid"])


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