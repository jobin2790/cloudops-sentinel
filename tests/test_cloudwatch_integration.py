from src import main
from botocore.exceptions import ClientError, BotoCoreError
def test_cloudwatch_access_denied(monkeypatch, capsys):
    def raise_access_denied(**kwargs):
        raise ClientError(
            {
                "Error": {
                    "Code": "AccessDenied",
                    "Message": "Access denied"
                }
            },
            "GetMetricStatistics"
        )

    monkeypatch.setattr(
        main,
        "get_ec2_cpu_utilization",
        raise_access_denied
    )

    result = main.process_cloudwatch_metric(
        "i-0123456789abcdef0",
        "ap-south-1"
    )

    output = capsys.readouterr().out

    assert result is None
    assert "AccessDenied" in output
    assert "Check your IAM permissions" in output


def test_cloudwatch_connection_error(monkeypatch, capsys):
    def raise_connection_error(**kwargs):
        raise BotoCoreError()

    monkeypatch.setattr(
        main,
        "get_ec2_cpu_utilization",
        raise_connection_error
    )

    result = main.process_cloudwatch_metric(
        "i-0123456789abcdef0",
        "ap-south-1"
    )

    output = capsys.readouterr().out

    assert result is None
    assert "AWS connection or configuration error" in output


def test_cloudwatch_invalid_input(monkeypatch, capsys):
    def raise_invalid_input(**kwargs):
        raise ValueError("Invalid EC2 instance ID")

    monkeypatch.setattr(
        main,
        "get_ec2_cpu_utilization",
        raise_invalid_input
    )

    result = main.process_cloudwatch_metric(
        "invalid-instance",
        "ap-south-1"
    )

    output = capsys.readouterr().out

    assert result is None
    assert "Invalid input" in output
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

