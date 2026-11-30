
import psutil
from datetime import datetime, timezone


def collect_system_metrics(interval=1):

    if interval <= 0:
        raise ValueError("Interval must be greater than zero")

    cpu_usage = psutil.cpu_percent(interval=interval)

    memory_usage = psutil.virtual_memory().percent

    disk_usage = psutil.disk_usage("/").percent

    metrics = {
        "cpu_usage": cpu_usage,
        "memory_usage": memory_usage,
        "disk_usage": disk_usage,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    return metrics


if __name__ == "__main__":
    result = collect_system_metrics()
    print("System Monitoring Results:")
    print(result)

