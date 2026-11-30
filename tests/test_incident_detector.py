
import pytest

from src.detection.incident_detector import detect_cpu_incident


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

