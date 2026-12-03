
from src import main


def test_cloudwatch_no_metrics(monkeypatch):
    monkeypatch.setattr(
        main,
        "get_ec2_cpu_utilization",
        lambda **kwargs: None
    )

    result = main.process_cloudwatch_metric(
        "i-0123456789abcdef0",
        "ap-south-1"
    )

    assert result is None


def test_cloudwatch_normal_cpu(monkeypatch):
    monkeypatch.setattr(
        main,
        "get_ec2_cpu_utilization",
        lambda **kwargs: {"cpu_usage": 45.0}
    )

    saved_incidents = []
    monkeypatch.setattr(
        main,
        "save_incident",
        lambda incident: saved_incidents.append(incident)
    )

    result = main.process_cloudwatch_metric(
        "i-0123456789abcdef0",
        "ap-south-1"
    )

    assert result is None
    assert saved_incidents == []


def test_cloudwatch_high_cpu(monkeypatch):
    monkeypatch.setattr(
        main,
        "get_ec2_cpu_utilization",
        lambda **kwargs: {"cpu_usage": 85.0}
    )

    saved_incidents = []
    monkeypatch.setattr(
        main,
        "save_incident",
        lambda incident: saved_incidents.append(incident)
    )

    result = main.process_cloudwatch_metric(
        "i-0123456789abcdef0",
        "ap-south-1"
    )

    assert result["severity"] == "WARNING"
    assert result["source"] == "AWS_CLOUDWATCH"
    assert result["instance_id"] == "i-0123456789abcdef0"
    assert len(saved_incidents) == 1

