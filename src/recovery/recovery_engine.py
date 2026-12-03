def recommend_recovery_action(incident):
    """
    Recommend a recovery action based on incident severity.
    Does not execute any system changes.
    """

    if not isinstance(incident, dict):
        raise ValueError("Incident must be a dictionary")

    severity = incident.get("severity")

    if severity == "WARNING":
        return {
            "action": "INVESTIGATE",
            "description": "Investigate high CPU usage and identify resource-heavy processes.",
            "approval_required": False
        }

    elif severity == "CRITICAL":
        return {
            "action": "MANUAL_REVIEW",
            "description": "Escalate the critical incident. Review processes and approve recovery before taking action.",
            "approval_required": True
        }

    return {
        "action": "NO_ACTION",
        "description": "No recovery action is required.",
        "approval_required": False
    }