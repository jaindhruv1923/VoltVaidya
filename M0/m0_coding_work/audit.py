"""
Audit logger for VoltVaidya.
Provides immutable JSONL audit trails for all routing decisions.
"""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from typing import Any, Dict

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_LOG_PATH = str(BASE_DIR / "logs" / "audit.jsonl")


def log_decision(
    input_summary: Dict[str, Any],
    chosen_agent: str,
    reason: str,
    used_fallback: bool = False,
    log_path: str = DEFAULT_LOG_PATH,
) -> Dict[str, Any]:
    """
    Append an agent routing decision to the persistent audit log.
    WHAT: Serializes input telemetry, selected specialist, justification, and fallback flag into a JSONL entry.
    WHY: Preserves decision transparency and accountability for appliance maintenance recommendations.
    """
    target_log_path = log_path or DEFAULT_LOG_PATH
    safe_input_summary = input_summary if input_summary is not None else {}

    log_dir = os.path.dirname(os.path.abspath(target_log_path))
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
    
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "input_summary": safe_input_summary,
        "chosen_agent": chosen_agent,
        "reason": reason,
        "used_fallback": bool(used_fallback),
    }
    
    with open(target_log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, default=str) + "\n")
        
    return entry
