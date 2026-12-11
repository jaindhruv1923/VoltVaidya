"""
Anomaly detection agent stub for VoltVaidya.
Placeholder module for statistical anomaly detection and degradation scoring.
"""

from typing import Dict, Any


def run(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute anomaly detection stub.
    WHAT: Returns a placeholder response acknowledging input payload.
    WHY: Acts as interface boundary until Milestone 1 anomaly detection is implemented.
    """
    if not isinstance(payload, dict):
        raise TypeError("payload must be a dictionary")
    return {"agent": "anomaly", "status": "stub", "note": "not implemented yet"}
