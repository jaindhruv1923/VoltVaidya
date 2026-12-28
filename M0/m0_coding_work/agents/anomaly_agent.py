"""
Anomaly detection agent stub for VoltVaidya.
Placeholder module for statistical anomaly detection and degradation scoring.
"""

from typing import Any, Dict, Final

__all__ = ["run"]

_STUB_RESPONSE: Final[Dict[str, Any]] = {
    "agent": "anomaly",
    "status": "stub",
    "note": "not implemented yet",
}


def run(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute anomaly detection stub.
    WHAT: Returns a placeholder response acknowledging input payload.
    WHY: Acts as interface boundary until Milestone 1 anomaly detection is implemented.
    """
    if not isinstance(payload, dict):
        raise TypeError("payload must be a dictionary")
    return _STUB_RESPONSE.copy()
