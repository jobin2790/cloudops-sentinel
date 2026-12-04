
import pytest

from src.detection.incident_detector import (
    detect_cpu_incident,
    detect_memory_incident,
    detect_disk_incident
)


def test_normal_cpu():
    result = detect_cpu_incident(45)
    assert result is None


def test_high_cpu():
    result = detect_cpu_incident(85)
    assert result["incident_type"] == "HIGH_CPU_UTILIZATION"
    assert result["severity"] == "WARNING"
    assert result["status"] == "DETECTED"


def test_critical_cpu():
    result = detect_cpu_incident(98)
    assert result["severity"] == "CRITICAL"


def test_invalid_cpu():
    with pytest.raises(ValueError):
        detect_cpu_incident(150)


def test_high_memory():
    result = detect_memory_incident(85)
    assert result["incident_type"] == "HIGH_MEMORY_UTILIZATION"
    assert result["severity"] == "WARNING"


def test_critical_memory():
    result = detect_memory_incident(97)
    assert result["severity"] == "CRITICAL"


def test_normal_memory():
    assert detect_memory_incident(50) is None


def test_invalid_memory():
    with pytest.raises(ValueError):
        detect_memory_incident(110)


def test_high_disk():
    result = detect_disk_incident(85)
    assert result["incident_type"] == "HIGH_DISK_UTILIZATION"
    assert result["severity"] == "WARNING"


def test_critical_disk():
    result = detect_disk_incident(98)
    assert result["severity"] == "CRITICAL"


def test_normal_disk():
    assert detect_disk_incident(50) is None


def test_invalid_disk():
    with pytest.raises(ValueError):
        detect_disk_incident(-5)
