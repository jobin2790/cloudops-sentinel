
from src.detection.incident_detector import detect_cpu_incident
from src.reporting.incident_report import save_incident
from src.reporting.incident_history import (
    get_incident_history,
    analyze_incidents,
    filter_incidents
)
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


def display_incident_history(severity=None, source=None):

    incidents = get_incident_history()

    filtered = filter_incidents(
        incidents,
        severity=severity,
        source=source
    )

    print("\n=== Incident History ===")

    if not filtered:
        print("No matching incidents found.")
        return

    for index, incident in enumerate(
        reversed(filtered), start=1
    ):
        print(f"\nIncident #{index}")
        print(f"Severity: {incident.get('severity', 'Unknown')}")
        print(f"CPU Usage: {incident.get('cpu_usage', 'Unknown')}%")
        print(f"Timestamp: {incident.get('timestamp', 'Unknown')}")
        print(f"Source: {incident.get('source', 'LOCAL_SYSTEM')}")

        if incident.get("instance_id"):
            print(f"EC2 Instance: {incident['instance_id']}")

    summary = analyze_incidents(filtered)

    print("\n=== Filtered Incident Summary ===")
    print(f"Total incidents: {summary['total_incidents']}")
    print(f"Warning incidents: {summary['warning_incidents']}")
    print(f"Critical incidents: {summary['critical_incidents']}")


def main():

    print("\n=== CloudOps Sentinel ===")
    print("1. Monitor local system")
    print("2. Monitor AWS EC2 instance")
    print("3. View all incidents")
    print("4. View Critical incidents")
    print("5. View Warning incidents")
    print("6. View AWS CloudWatch incidents")
    print("7. View Local System incidents")

    choice = input("\nSelect an option (1-7): ").strip()

    if choice == "1":

        metrics = collect_system_metrics()

        print("\nCollected local system metrics:")
        print(metrics)

        process_cpu_metric(metrics["cpu_usage"])

    elif choice == "2":

        instance_id = input("Enter EC2 instance ID: ").strip()
        region_name = input("Enter AWS region: ").strip()

        process_cloudwatch_metric(instance_id, region_name)

    elif choice == "3":
        display_incident_history()

    elif choice == "4":
        display_incident_history(severity="CRITICAL")

    elif choice == "5":
        display_incident_history(severity="WARNING")

    elif choice == "6":
        display_incident_history(source="AWS_CLOUDWATCH")

    elif choice == "7":
        display_incident_history(source="LOCAL_SYSTEM")

    else:
        print("Invalid selection. Choose 1-7.")


if __name__ == "__main__":
    main()
