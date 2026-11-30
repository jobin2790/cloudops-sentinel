
from datetime import datetime, timezone


def detect_cpu_incident(cpu_percent, threshold=80.0):

    if not 0 <= cpu_percent <= 100:
        raise ValueError("CPU usage must be between 0 and 100")

    if not 0 <= threshold <= 100:
        raise ValueError("Threshold must be between 0 and 100")

    if cpu_percent >= threshold:

        severity = "CRITICAL" if cpu_percent >= 95 else "WARNING"

        incident = {
            "incident_type": "HIGH_CPU_UTILIZATION",
            "cpu_usage": cpu_percent,
            "threshold": threshold,
            "severity": severity,
            "status": "DETECTED",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

        return incident

    return None

