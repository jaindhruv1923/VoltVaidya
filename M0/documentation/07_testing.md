# 07 - Testing Strategy and Verification

This document details the automated testing approach used for Milestone 0, explaining the scope, test cases, and boundaries of the test suite.

---

## Testing Philosophy for M0
1. **Deterministic Unit Tests**: Fast, deterministic, and runnable offline without dependencies on live sensors, internet connections, or GPU hardware.
2. **Defensive Boundary Testing**: Thoroughly test edge cases and malformed LLM outputs to verify that the coordinator never crashes.
3. **No Pollution of Production Data**: Tests run against temporary directories (`tmp_path`) and mock functions, ensuring production audit logs (`logs/audit.jsonl`) remain pristine.

---

## Test Suite Breakdown

### 1. `tests/test_summary.py`
Tests the statistical feature engineering in `telemetry.py`.

- **Test**: `test_build_summary_trend_and_pct_change(sample_csv)`
  - **What It Checks**:
    - Generates a temporary synthetic CSV file using `save_sample_data()`.
    - Verifies that total row count is exactly 200.
    - Verifies that `trend` is classified as `"rising"`.
    - Verifies that `pct_change` is within the expected synthetic drift bounds ($10.0\% \le \text{pct\_change} \le 20.0\%$).
    - Verifies that recent wattage exceeds the baseline mean.
    - Confirms `mean_watts` and `std_watts` exist in the summary.
  - **Why It Matters**: Ensures that downstream agents receive accurate numerical representations of power consumption.

### 2. `tests/test_audit_log.py`
Tests the persistence and formatting of audit records in `audit.py`.

- **Test**: `test_log_decision_writes_valid_jsonl(tmp_path)`
  - **What It Checks**:
    - Writes an audit entry to an isolated temporary file path (`tmp_path / "test_audit.jsonl"`).
    - Asserts that exactly one line is written.
    - Deserializes the line with `json.loads` to prove valid JSON syntax.
    - Verifies that all required keys are present: `timestamp`, `input_summary`, `chosen_agent`, `reason`, `used_fallback`.
    - Parses `timestamp` with `datetime.fromisoformat()` to confirm strict ISO 8601 compliance.
  - **Why It Matters**: Guarantees that audit trails are legally and operationally trustworthy without modifying the active production log.

### 3. `tests/test_coordinator.py`
Tests the defensive routing and sanitization logic in `agents/coordinator.py` using `monkeypatch` to mock `call_llm()`.

- **Fixture**: `mock_coordinator_audit(monkeypatch)`:
  - Automatically intercepts `coordinator.log_decision` with a no-op function during testing to prevent fallback test cases from polluting `logs/audit.jsonl`.
- **Test 1**: `test_valid_json_routing(monkeypatch)`:
  - Mocks `call_llm` returning `'{"next_agent": "anomaly", "reason": "Drift detected in consumption."}'`.
  - Asserts correct routing to `anomaly` and matching reason string.
- **Test 2**: `test_markdown_and_think_tag_cleaning(monkeypatch)`:
  - Mocks `call_llm` returning output wrapped with `<think>` tags and markdown ` ```json ` blocks.
  - Verifies that the parser strips reasoning and code fences cleanly before parsing.
- **Test 3**: `test_garbage_reply_triggers_fallback(monkeypatch)`:
  - Mocks `call_llm` returning unstructured conversational text: `"I cannot parse this telemetry data properly."`.
  - Verifies that the system does not crash and safely falls back to: `{"next_agent": "anomaly", "reason": "fallback: unparseable model output"}`.
- **Test 4**: `test_unknown_agent_triggers_fallback(monkeypatch)`:
  - Mocks `call_llm` returning valid JSON but with a hallucinated agent: `'{"next_agent": "hallucinated_agent", "reason": "Need outside help."}'`.
  - Verifies that whitelist validation catches the unknown agent and triggers the fallback to `anomaly`.

---

## What the Tests Do NOT Check (Out of Scope)
- **Real LLM Output Quality**: Unit tests mock `call_llm()`. They test the coordinator's *parsing and handling* of strings, not the intellectual accuracy of the local `qwen3:4b` weights. (Real model behavior is verified separately in `main.py`).
- **Live Sensor Telemetry**: Unit tests use synthetic CSV data; physical smart plugs (Tuya/Shelly) are planned for Milestone 8.
- **Specialist Agent Internals**: Anomaly detection, RAG retrieval, guardrails, and schedulers are stubs in M0; their internal logic will be tested in M1–M6.

---

## How to Run the Tests

From `M0/m0_coding_work/`:
```powershell
..\..\.venv\Scripts\pytest -v
```

### Verified Execution Output:
```text
============================= test session starts =============================
platform win32 -- Python 3.14.7, pytest-9.1.1, pluggy-1.6.0
rootdir: C:\Users\jaind\Desktop\Projects\VoltVaidya\M0\m0_coding_work
configfile: pytest.ini
plugins: anyio-4.15.1
collecting ... collected 6 items

tests/test_audit_log.py::test_log_decision_writes_valid_jsonl PASSED     [ 16%]
tests/test_coordinator.py::test_valid_json_routing PASSED                [ 33%]
tests/test_coordinator.py::test_markdown_and_think_tag_cleaning PASSED   [ 50%]
tests/test_coordinator.py::test_garbage_reply_triggers_fallback PASSED   [ 66%]
tests/test_coordinator.py::test_unknown_agent_triggers_fallback PASSED   [ 83%]
tests/test_summary.py::test_build_summary_trend_and_pct_change PASSED    [100%]

============================== 6 passed in 5.83s ==============================
```
