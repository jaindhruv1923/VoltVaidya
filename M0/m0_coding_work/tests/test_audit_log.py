"""
Unit tests for audit logging functionality.
Verifies JSONL persistence and schema compliance in an isolated temporary directory.
"""
from datetime import datetime
import json
import pytest
from audit import log_decision


def test_log_decision_writes_valid_jsonl(tmp_path):
    """
    Verify that log_decision appends a valid JSON line with all mandatory audit fields.
    WHAT: Logs a decision to a temporary file, deserializes the written line, and checks schema.
    WHY: Assures compliance with audit trail integrity requirements without polluting production logs.
    """
    log_file = str(tmp_path / "test_audit.jsonl")
    dummy_summary = {"n_rows": 200, "pct_change": 14.8, "trend": "rising"}
    
    result = log_decision(
        input_summary=dummy_summary,
        chosen_agent="anomaly",
        reason="Power consumption shows an upward trend.",
        used_fallback=False,
        log_path=log_file,
    )
    
    assert result["chosen_agent"] == "anomaly"
    
    with open(log_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    assert len(lines) == 1
    record = json.loads(lines[0])
    
    # Check required keys
    required_keys = {"timestamp", "input_summary", "chosen_agent", "reason", "used_fallback"}
    assert required_keys.issubset(record.keys())
    
    # Verify field values and ISO timestamp
    assert record["chosen_agent"] == "anomaly"
    assert record["reason"] == "Power consumption shows an upward trend."
    assert record["used_fallback"] is False
    assert record["input_summary"] == dummy_summary
    datetime.fromisoformat(record["timestamp"])
