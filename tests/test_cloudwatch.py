
from datetime import datetime, timezone
from unittest.mock import Mock

import pytest

from src.monitoring.cloudwatch import get_ec2_cpu_utilization


def test_get_ec2_cpu_utilization():

    client = Mock()

    client.get_metric_statistics.return_value = {
        "Datapoints": [
            {
                "Timestamp": datetime(
                    2026, 12, 1, 10, 0,
                    tzinfo=timezone.utc
                ),
                "Average": 75.5,
                "Unit": "Percent"
            }
        ]
    }

    result = get_ec2_cpu_utilization(
        "i-1234567890abcdef0",
        "ap-south-1",
        cloudwatch_client=client
    )

    assert result["cpu_usage"] == 75.5
    assert result["unit"] == "Percent"
    assert result["instance_id"] == "i-1234567890abcdef0"


def test_no_cloudwatch_datapoints():

    client = Mock()
    client.get_metric_statistics.return_value = {
        "Datapoints": []
    }

    result = get_ec2_cpu_utilization(
        "i-1234567890abcdef0",
        "ap-south-1",
        cloudwatch_client=client
    )

    assert result is None


def test_invalid_instance_id():

    with pytest.raises(ValueError):
        get_ec2_cpu_utilization(
            "invalid-instance",
            "ap-south-1"
        )


def test_invalid_period():

    with pytest.raises(ValueError):
        get_ec2_cpu_utilization(
            "i-1234567890abcdef0",
            "ap-south-1",
            period=30
        )

