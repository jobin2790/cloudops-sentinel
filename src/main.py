
from src.detection.incident_detector import detect_cpu_incident
from src.reporting.incident_report import save_incident
from src.monitoring.system_monitor import collect_system_metrics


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

    return incident


def main():
    metrics = collect_system_metrics()

    print("Collected system metrics:")
    print(metrics)

    process_cpu_metric(metrics["cpu_usage"])


if __name__ == "__main__":
    main()

