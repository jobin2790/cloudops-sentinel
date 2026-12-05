
import json
import pytest

from src.reporting.incident_lifecycle import (
    acknowledge_incident,
    resolve_incident
)

from src.reporting.incident_report import save_incident

from src.reporting.incident_history import (
    get_incident_history,
    analyze_incidents,
    filter_incidents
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


def test_history_shows_acknowledged_status(tmp_path):
    incident_file = tmp_path / "incidents.jsonl"
    event_file = tmp_path / "incident_events.jsonl"

    incident = {
        "incident_type": "HIGH_CPU_UTILIZATION",
        "cpu_usage": 96,
        "severity": "CRITICAL",
        "status": "DETECTED",
        "timestamp": "2026-12-06T10:00:00+00:00"
    }

    save_incident(incident, incident_file)

    acknowledge_incident(
        incident["incident_id"],
        actor="Jobin",
        file_path=event_file,
        incident_file=incident_file
    )

    history = get_incident_history(
        file_path=incident_file,
        event_file=event_file
    )

    assert history[0]["status"] == "ACKNOWLEDGED"


def test_history_shows_resolved_status(tmp_path):
    incident_file = tmp_path / "incidents.jsonl"
    event_file = tmp_path / "incident_events.jsonl"

    incident = {
        "incident_type": "HIGH_CPU_UTILIZATION",
        "cpu_usage": 96,
        "severity": "CRITICAL",
        "status": "DETECTED",
        "timestamp": "2026-12-06T10:00:00+00:00"
    }

    save_incident(incident, incident_file)

    acknowledge_incident(
        incident["incident_id"],
        actor="Jobin",
        note="Investigation started",
        file_path=event_file,
        incident_file=incident_file
    )

    resolve_incident(
        incident["incident_id"],
        actor="Jobin",
        note="Issue fixed",
        file_path=event_file,
        incident_file=incident_file
    )

    history = get_incident_history(
        file_path=incident_file,
        event_file=event_file
    )

    assert history[0]["status"] == "RESOLVED"


def test_missing_log_file(tmp_path):
    log_file = tmp_path / "missing.jsonl"

    result = get_incident_history(log_file)

    assert result == []


def test_filter_critical_incidents():
    incidents = [
        {"severity": "WARNING"},
        {"severity": "CRITICAL"},
        {"severity": "CRITICAL"}
    ]

    result = filter_incidents(incidents, severity="CRITICAL")

    assert len(result) == 2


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
        {"severity": "CRITICAL", "source": "AWS_CLOUDWATCH"},
        {"severity": "WARNING", "source": "LOCAL_SYSTEM"}
    ]

    result = filter_incidents(incidents, source="AWS_CLOUDWATCH")

    assert len(result) == 2


def test_filter_by_severity_and_source():
    incidents = [
        {"severity": "CRITICAL", "source": "AWS_CLOUDWATCH"},
        {"severity": "WARNING", "source": "AWS_CLOUDWATCH"},
        {"severity": "CRITICAL", "source": "LOCAL_SYSTEM"}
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

    assert result == {
        "total_incidents": 4,
        "warning_incidents": 2,
        "critical_incidents": 1
    }


def test_invalid_json_record(tmp_path):
    log_file = tmp_path / "incidents.jsonl"
    log_file.write_text("{invalid json}\n", encoding="utf-8")

    with pytest.raises(ValueError):
        get_incident_history(log_file)


def test_invalid_incident_list():
    with pytest.raises(ValueError):
        analyze_incidents("invalid")


def test_invalid_incident_item():
    with pytest.raises(ValueError):
        analyze_incidents(["invalid"])
