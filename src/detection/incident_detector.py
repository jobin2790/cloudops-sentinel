
from datetime import datetime, timezone


def _detect_resource_incident(
    usage_percent,
    resource_name,
    threshold=80.0
):
    if not isinstance(usage_percent, (int, float)) or not 0 <= usage_percent <= 100:
        raise ValueError("Resource usage must be between 0 and 100")

    if not isinstance(threshold, (int, float)) or not 0 <= threshold <= 100:
        raise ValueError("Threshold must be between 0 and 100")

    if usage_percent >= threshold:
        severity = "CRITICAL" if usage_percent >= 95 else "WARNING"

        return {
            "incident_type": f"HIGH_{resource_name}_UTILIZATION",
            f"{resource_name.lower()}_usage": usage_percent,
            "threshold": threshold,
            "severity": severity,
            "status": "DETECTED",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    return None


def detect_cpu_incident(cpu_percent, threshold=80.0):
    return _detect_resource_incident(
        cpu_percent,
        "CPU",
        threshold
    )


def detect_memory_incident(memory_percent, threshold=80.0):
    return _detect_resource_incident(
        memory_percent,
        "MEMORY",
        threshold
    )


def detect_disk_incident(disk_percent, threshold=80.0):
    return _detect_resource_incident(
        disk_percent,
        "DISK",
        threshold
    )
