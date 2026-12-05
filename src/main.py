
import os

from dotenv import load_dotenv
from botocore.exceptions import BotoCoreError, ClientError

from src.notifications.sns_notifier import send_sns_notification
from src.detection.incident_detector import (
    detect_cpu_incident,
    detect_memory_incident,
    detect_disk_incident,
)
from src.reporting.incident_report import save_incident
from src.reporting.incident_lifecycle import (
    acknowledge_incident,
    resolve_incident,
)
from src.reporting.incident_history import (
    get_incident_history,
    analyze_incidents,
    filter_incidents,
)
from src.monitoring.system_monitor import collect_system_metrics
from src.monitoring.cloudwatch import get_ec2_cpu_utilization
from src.recovery.recovery_engine import recommend_recovery_action


load_dotenv()
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN")


def send_critical_incident_alert(incident):
    """Send an SNS email notification for critical incidents."""

    if incident.get("severity") != "CRITICAL":
        return

    if not SNS_TOPIC_ARN:
        print("SNS notification skipped: SNS_TOPIC_ARN is not configured.")
        return

    incident_type = incident.get("incident_type", "Unknown")
    source = incident.get("source", "Unknown")

    subject = "CRITICAL: CloudOps Sentinel Incident"

    message = (
        "A critical incident has been detected.\n\n"
        f"Incident ID: {incident.get('incident_id', 'Unknown')}\n"
        f"Incident Type: {incident_type}\n"
        f"Severity: {incident['severity']}\n"
        f"Source: {source}\n"
        f"Timestamp: {incident.get('timestamp', 'Unknown')}\n"
        f"CPU Usage: {incident.get('cpu_usage', 'N/A')}\n"
        f"Memory Usage: {incident.get('memory_usage', 'N/A')}\n"
        f"Disk Usage: {incident.get('disk_usage', 'N/A')}\n"
        f"EC2 Instance: {incident.get('instance_id', 'N/A')}"
    )

    try:
        message_id = send_sns_notification(
            subject=subject,
            message=message,
            topic_arn=SNS_TOPIC_ARN,
        )
        print(f"SNS alert sent successfully. Message ID: {message_id}")

    except (ClientError, BotoCoreError, ValueError) as error:
        print(f"Unable to send SNS notification: {error}")


def process_resource_metric(usage_percent, resource_name, detector):
    incident = detector(usage_percent)

    if incident is None:
        print(f"{resource_name} usage normal: {usage_percent}%")
        return None

    incident["source"] = "LOCAL_SYSTEM"

    save_incident(incident)
    send_critical_incident_alert(incident)

    print(
        f"Incident detected: {incident['severity']} "
        f"{resource_name} usage: {usage_percent}%"
    )

    recovery = recommend_recovery_action(incident)

    print("\n--- Recovery Recommendation ---")
    print(f"Action: {recovery['action']}")
    print(f"Description: {recovery['description']}")
    print(f"Approval Required: {recovery['approval_required']}")

    return incident


def process_cpu_metric(cpu_percent):
    return process_resource_metric(
        cpu_percent,
        "CPU",
        detect_cpu_incident,
    )


def process_local_system_metrics(metrics):
    print("\n=== Processing Local System Metrics ===")

    incidents = []

    resources = [
        ("CPU", "cpu_usage", detect_cpu_incident),
        ("MEMORY", "memory_usage", detect_memory_incident),
        ("DISK", "disk_usage", detect_disk_incident),
    ]

    for resource_name, metric_key, detector in resources:
        incident = process_resource_metric(
            metrics[metric_key],
            resource_name,
            detector,
        )

        if incident is not None:
            incidents.append(incident)

    return incidents


def process_cloudwatch_metric(instance_id, region_name):
    try:
        metric = get_ec2_cpu_utilization(
            instance_id=instance_id,
            region_name=region_name,
        )

    except ClientError as error:
        error_code = error.response.get("Error", {}).get("Code", "Unknown")
        print(f"AWS API error: {error_code}")

        if error_code in ["AccessDenied", "AccessDeniedException"]:
            print("Check your IAM permissions.")
        elif error_code in [
            "InvalidInstanceID.NotFound",
            "InvalidInstanceID.Malformed",
        ]:
            print("Check the EC2 instance ID and AWS region.")
        else:
            print("Unable to retrieve CloudWatch metrics.")

        return None

    except BotoCoreError as error:
        print(f"AWS connection or configuration error: {error}")
        return None

    except ValueError as error:
        print(f"Invalid input: {error}")
        return None

    if metric is None:
        print(f"No CloudWatch CPU metrics found for {instance_id}.")
        print("The instance may be stopped, new, or have no recent metrics.")
        return None

    cpu_percent = metric["cpu_usage"]
    incident = detect_cpu_incident(cpu_percent)

    if incident is None:
        print(f"AWS EC2 CPU usage normal: {cpu_percent}%")
        return None

    incident["source"] = "AWS_CLOUDWATCH"
    incident["instance_id"] = instance_id

    save_incident(incident)
    send_critical_incident_alert(incident)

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
        source=source,
    )

    print("\n=== Incident History ===")

    if not filtered:
        print("No matching incidents found.")
        return

    for index, incident in enumerate(reversed(filtered), start=1):
        print(f"\nIncident #{index}")
        print(f"ID: {incident.get('incident_id', 'Not available')}")
        print(f"Type: {incident.get('incident_type', 'Unknown')}")
        print(f"Severity: {incident.get('severity', 'Unknown')}")
        print(f"Status: {incident.get('status', 'DETECTED')}")

        for metric_key in [
            "cpu_usage",
            "memory_usage",
            "disk_usage",
        ]:
            if metric_key in incident:
                print(f"{metric_key}: {incident[metric_key]}%")

        print(f"Timestamp: {incident.get('timestamp', 'Unknown')}")
        print(f"Source: {incident.get('source', 'LOCAL_SYSTEM')}")

        if incident.get("instance_id"):
            print(f"EC2 Instance: {incident['instance_id']}")

    summary = analyze_incidents(filtered)

    print("\n=== Filtered Incident Summary ===")
    print(f"Total incidents: {summary['total_incidents']}")
    print(f"Warning incidents: {summary['warning_incidents']}")
    print(f"Critical incidents: {summary['critical_incidents']}")


def manage_incident_lifecycle(action):
    """Acknowledge or resolve an incident using its unique ID."""

    if action == "ACKNOWLEDGED":
        required_status = "DETECTED"
        eligible_statuses = ["DETECTED"]
        action_function = acknowledge_incident

    elif action == "RESOLVED":
        required_status = "ACKNOWLEDGED"
        eligible_statuses = ["ACKNOWLEDGED"]
        action_function = resolve_incident

    else:
        print("Invalid incident action.")
        return

    incidents = get_incident_history()

    eligible_incidents = [
        incident
        for incident in incidents
        if incident.get("incident_id")
        and incident.get("status", "DETECTED") in eligible_statuses
    ]

    print(f"\n=== Incidents Available for {action} ===")

    if not eligible_incidents:
        print("No incidents are currently eligible for this action.")
        return

    for incident in reversed(eligible_incidents):
        print(
            f"\nID: {incident['incident_id']}\n"
            f"Type: {incident.get('incident_type', 'Unknown')}\n"
            f"Severity: {incident.get('severity', 'Unknown')}\n"
            f"Status: {incident.get('status', 'DETECTED')}"
        )

    incident_id = input("\nEnter incident ID: ").strip()

    selected_incident = next(
        (
            incident
            for incident in eligible_incidents
            if incident["incident_id"] == incident_id
        ),
        None,
    )

    if selected_incident is None:
        print("Incident not found or not eligible for this action.")
        return

    actor = input("Enter your name (actor): ").strip()

    if not actor:
        print("Actor name cannot be empty.")
        return

    note = input("Enter a note (optional): ").strip()

    try:
        action_function(
            incident_id=incident_id,
            actor=actor,
            note=note,
        )
        print(f"\nIncident successfully marked as {action}.")

    except (ValueError, OSError) as error:
        print(f"Unable to update incident: {error}")


def main():
    print("\n=== CloudOps Sentinel ===")
    print("1. Monitor local system")
    print("2. Monitor AWS EC2 instance")
    print("3. View all incidents")
    print("4. View Critical incidents")
    print("5. View Warning incidents")
    print("6. View AWS CloudWatch incidents")
    print("7. View Local System incidents")
    print("8. Acknowledge an incident")
    print("9. Resolve an incident")

    choice = input("\nSelect an option (1-9): ").strip()

    if choice == "1":
        metrics = collect_system_metrics()

        print("\nCollected local system metrics:")
        print(metrics)

        process_local_system_metrics(metrics)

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

    elif choice == "8":
        manage_incident_lifecycle("ACKNOWLEDGED")

    elif choice == "9":
        manage_incident_lifecycle("RESOLVED")

    else:
        print("Invalid selection. Choose 1-9.")


if __name__ == "__main__":
    main()
