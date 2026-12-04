
import boto3
from datetime import datetime, timedelta, timezone


def get_ec2_cpu_utilization(
    instance_id,
    region_name,
    lookback_minutes=15,
    period=300,
    cloudwatch_client=None
):
    if not isinstance(instance_id, str) or not instance_id.startswith("i-") or len(instance_id) != 19:
     raise ValueError("A valid EC2 instance ID is required")
    if not region_name:
        raise ValueError("AWS region is required")

    if lookback_minutes <= 0 or period < 60 or period % 60 != 0:
        raise ValueError("Invalid monitoring time configuration")

    client = cloudwatch_client

    if client is None:
        client = boto3.client(
            "cloudwatch",
            region_name=region_name
        )

    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(minutes=lookback_minutes)

    response = client.get_metric_statistics(
        Namespace="AWS/EC2",
        MetricName="CPUUtilization",
        Dimensions=[
            {
                "Name": "InstanceId",
                "Value": instance_id
            }
        ],
        StartTime=start_time,
        EndTime=end_time,
        Period=period,
        Statistics=["Average"]
    )

    datapoints = response.get("Datapoints", [])

    if not datapoints:
        return None

    latest = max(
        datapoints,
        key=lambda point: point["Timestamp"]
    )

    return {
        "instance_id": instance_id,
        "cpu_usage": latest["Average"],
        "timestamp": latest["Timestamp"].isoformat(),
        "unit": latest.get("Unit", "Percent")
    }


if __name__ == "__main__":
    print("CloudWatch monitoring module ready.")

