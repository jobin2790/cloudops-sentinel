
from src.detection.incident_detector import detect_cpu_incident
from src.reporting.incident_report import save_incident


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


if __name__ == "__main__":
    process_cpu_metric(45)
    process_cpu_metric(85)
    process_cpu_metric(96)

