
import pytest
from unittest.mock import Mock

from src.notifications.sns_notifier import send_sns_notification


def test_send_sns_notification_success():
    mock_sns = Mock()
    mock_sns.publish.return_value = {"MessageId": "test-message-123"}

    result = send_sns_notification(
        subject="CloudOps Sentinel Alert",
        message="CPU usage is critical.",
        topic_arn="arn:aws:sns:ap-south-1:123456789012:test-topic",
        sns_client=mock_sns,
    )

    assert result == "test-message-123"
    mock_sns.publish.assert_called_once_with(
        TopicArn="arn:aws:sns:ap-south-1:123456789012:test-topic",
        Subject="CloudOps Sentinel Alert",
        Message="CPU usage is critical.",
    )


@pytest.mark.parametrize(
    "subject, message, topic_arn",
    [
        ("", "Test message", "test-topic"),
        ("Test subject", "", "test-topic"),
        ("Test subject", "Test message", ""),
    ],
)
def test_send_sns_notification_rejects_empty_values(
    subject, message, topic_arn
):
    with pytest.raises(ValueError):
        send_sns_notification(
            subject=subject,
            message=message,
            topic_arn=topic_arn,
            sns_client=Mock(),
        )
