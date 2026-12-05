
import boto3


def send_sns_notification(
    subject,
    message,
    topic_arn,
    region_name="ap-south-1",
    sns_client=None,
):
    """Publish an incident notification to an AWS SNS topic."""

    if not isinstance(subject, str) or not subject.strip():
        raise ValueError("Subject must not be empty.")

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Message must not be empty.")

    if not isinstance(topic_arn, str) or not topic_arn.strip():
        raise ValueError("SNS topic ARN must not be empty.")

    if sns_client is None:
        sns_client = boto3.client("sns", region_name=region_name)

    response = sns_client.publish(
        TopicArn=topic_arn,
        Subject=subject,
        Message=message,
    )

    return response["MessageId"]
