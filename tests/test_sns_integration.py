from unittest.mock import patch

from src import main


def test_critical_incident_sends_notification():
    incident = {
        "severity": "CRITICAL",
        "incident_type": "HIGH_CPU_UTILIZATION",
        "source": "LOCAL_SYSTEM",
        "cpu_usage": 98.0,
    }

    with patch.object(main, "SNS_TOPIC_ARN", "test-topic"):
        with patch.object(
            main,
            "send_sns_notification",
            return_value="test-message-123"
        ) as mock_send:

            main.send_critical_incident_alert(incident)

    mock_send.assert_called_once()


def test_warning_incident_does_not_send_notification():
    incident = {
        "severity": "WARNING",
        "incident_type": "HIGH_CPU_UTILIZATION",
        "source": "LOCAL_SYSTEM",
    }

    with patch.object(main, "send_sns_notification") as mock_send:
        main.send_critical_incident_alert(incident)

    mock_send.assert_not_called()


def test_missing_sns_topic_skips_notification():
    incident = {
        "severity": "CRITICAL",
        "incident_type": "HIGH_CPU_UTILIZATION",
        "source": "LOCAL_SYSTEM",
    }

    with patch.object(main, "SNS_TOPIC_ARN", None):
        with patch.object(
            main,
            "send_sns_notification"
        ) as mock_send:

            main.send_critical_incident_alert(incident)

    mock_send.assert_not_called()