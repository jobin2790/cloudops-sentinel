import pytest

from src.recovery.recovery_engine import recommend_recovery_action


def test_warning_incident():
    incident = {"severity": "WARNING"}

    result = recommend_recovery_action(incident)

    assert result["action"] == "INVESTIGATE"
    assert result["approval_required"] is False


def test_critical_incident():
    incident = {"severity": "CRITICAL"}

    result = recommend_recovery_action(incident)

    assert result["action"] == "MANUAL_REVIEW"
    assert result["approval_required"] is True


def test_normal_incident():
    incident = {"severity": "NORMAL"}

    result = recommend_recovery_action(incident)

    assert result["action"] == "NO_ACTION"


def test_invalid_incident():
    with pytest.raises(ValueError):
        recommend_recovery_action("invalid")