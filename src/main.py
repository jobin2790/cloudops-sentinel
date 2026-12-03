from src.detection.incident_detector import detect_cpu_incident
from src.reporting.incident_report import save_incident
from src.monitoring.system_monitor import collect_system_metrics
from src.monitoring.cloudwatch import get_ec2_cpu_utilization
from src.recovery.recovery_engine import recommend_recovery_action


def process_cpu_metric(cpu_percent):

    incident = detect_cpu_incident(cpu_percent)

    if incident is None:
        print(f"CPU usage normal: {cpu_percent}%")
        return None

    save_incident(incident)

    print(
        f"Incident detected: {incident['severity']} "
        f"CPU usage: {cpu_percent}%"
    )

    recovery = recommend_recovery_action(incident)

    print("\n--- Recovery Recommendation ---")
    print(f"Action: {recovery['action']}")
    print(f"Description: {recovery['description']}")
    print(f"Approval Required: {recovery['approval_required']}")

    return incident


def process_cloudwatch_metric(instance_id, region_name):

    metric = get_ec2_cpu_utilization(
        instance_id=instance_id,
        region_name=region_name
    )

    if metric is None:
        print(f"No CloudWatch CPU metrics found for {instance_id}")
        return None

    cpu_percent = metric["cpu_usage"]

    incident = detect_cpu_incident(cpu_percent)

    if incident is None:
        print(f"AWS EC2 CPU usage normal: {cpu_percent}%")
        return None

    incident["source"] = "AWS_CLOUDWATCH"
    incident["instance_id"] = instance_id

    save_incident(incident)

    print(
        f"AWS EC2 incident detected: {incident['severity']} "
        f"CPU usage: {cpu_percent}%"
    )

    recovery = recommend_recovery_action(incident)

    print("\n--- Recovery Recommendation ---")
    print(f"Action: {recovery['action']}")
    print(f"Description: {recovery['description']}")
    print(f"Approval Required: {recovery['approval_required']}")

    return incident


def main():

    print("\n=== CloudOps Sentinel ===")
    print("1. Monitor local system")
    print("2. Monitor AWS EC2 instance")

    choice = input("Select monitoring mode (1 or 2): ").strip()

    if choice == "1":

        metrics = collect_system_metrics()

        print("\nCollected local system metrics:")
        print(metrics)

        process_cpu_metric(metrics["cpu_usage"])

    elif choice == "2":

        instance_id = input("Enter EC2 instance ID: ").strip()
        region_name = input("Enter AWS region: ").strip()

        process_cloudwatch_metric(instance_id, region_name)

    else:
        print("Invalid selection. Choose 1 or 2.")


if __name__ == "__main__":
    main()