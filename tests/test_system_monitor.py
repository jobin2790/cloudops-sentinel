
import pytest

from src.monitoring.system_monitor import collect_system_metrics


def test_collect_system_metrics():

    metrics = collect_system_metrics()

    assert 0 <= metrics["cpu_usage"] <= 100
    assert 0 <= metrics["memory_usage"] <= 100
    assert 0 <= metrics["disk_usage"] <= 100
    assert "timestamp" in metrics


def test_invalid_interval():

    with pytest.raises(ValueError):
        collect_system_metrics(interval=0)


def test_negative_interval():

    with pytest.raises(ValueError):
        collect_system_metrics(interval=-1)

