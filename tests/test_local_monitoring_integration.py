
from src import main


def test_local_monitoring_detects_all_three_resources(monkeypatch):
    saved_incidents = []

    monkeypatch.setattr(
        main,
        "save_incident",
        lambda incident: saved_incidents.append(incident)
    )

    metrics = {
        "cpu_usage": 96,
        "memory_usage": 85,
        "disk_usage": 98
    }

    incidents = main.process_local_system_metrics(metrics)

    assert len(incidents) == 3
    assert len(saved_incidents) == 3

    assert incidents[0]["incident_type"] == "HIGH_CPU_UTILIZATION"
    assert incidents[1]["incident_type"] == "HIGH_MEMORY_UTILIZATION"
    assert incidents[2]["incident_type"] == "HIGH_DISK_UTILIZATION"

    assert all(
        incident["source"] == "LOCAL_SYSTEM"
        for incident in incidents
    )


def test_local_monitoring_with_normal_metrics(monkeypatch):
    saved_incidents = []

    monkeypatch.setattr(
        main,
        "save_incident",
        lambda incident: saved_incidents.append(incident)
    )

    metrics = {
        "cpu_usage": 25,
        "memory_usage": 45,
        "disk_usage": 60
    }

    incidents = main.process_local_system_metrics(metrics)

    assert incidents == []
    assert saved_incidents == []


def test_local_monitoring_detects_only_high_memory(monkeypatch):
    saved_incidents = []

    monkeypatch.setattr(
        main,
        "save_incident",
        lambda incident: saved_incidents.append(incident)
    )

    metrics = {
        "cpu_usage": 25,
        "memory_usage": 90,
        "disk_usage": 60
    }

    incidents = main.process_local_system_metrics(metrics)

    assert len(incidents) == 1
    assert incidents[0]["incident_type"] == "HIGH_MEMORY_UTILIZATION"
    assert incidents[0]["severity"] == "WARNING"
    assert len(saved_incidents) == 1
