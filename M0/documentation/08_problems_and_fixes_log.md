# 08 - Problems and Fixes Engineering Log

This document records the exact technical challenges encountered during the development and restructuring of Milestone 0, along with the engineering solutions applied.

---

## 1. Pytest Module Import Failure (`ModuleNotFoundError`)

### The Problem
When running `.venv\Scripts\pytest -v` for the first time, pytest failed during test collection:
```text
ERROR tests/test_audit_log.py - ModuleNotFoundError: No module named 'audit'
ERROR tests/test_coordinator.py - ModuleNotFoundError: No module named 'agents'
ERROR tests/test_summary.py - ModuleNotFoundError: No module named 'telemetry'
```

### Root Cause
When executing `pytest` on Windows via a direct path to the virtualenv binary (`.venv\Scripts\pytest`), Python does not automatically prepend the current working directory to `sys.path`. As a result, test files importing root modules like `import audit` or `from agents import coordinator` failed to locate them.

### The Fix
Created a minimal `pytest.ini` file in the working root:
```ini
[pytest]
pythonpath = .
```
This tells pytest to automatically add the root folder to `sys.path`, resolving imports cleanly without needing complex package wrappers or `sys.path.append(os.getcwd())` hacks in every test file.

---

## 2. Google ADK Session Initialization

### The Problem
When executing `runner.run_async(...)` in Google ADK (`google-adk==2.9.2`), calling the runner directly on an uninitialized session resulted in a session-not-found error in `InMemorySessionService`.

### Root Cause
In ADK 2.9.2, the `Runner` expects a valid session record to exist in the `SessionService` before processing a new message. Unlike some stateless frameworks, ADK tracks conversation state explicitly.

### The Fix
In `agents/coordinator.py`, inside the isolated `call_llm` execution coroutine, we explicitly initialized the session before starting the event generator:
```python
async def _execute():
    await session_service.create_session(
        app_name="voltvaidya",
        user_id="user_1",
        session_id="session_1"
    )
    response_text = ""
    async for event in runner.run_async(user_id="user_1", session_id="session_1", new_message=msg):
        if hasattr(event, "is_final_response") and event.is_final_response():
            if event.content and event.content.parts:
                response_text = event.content.parts[0].text
    return response_text
```

---

## 3. `tests/test_coordinator.py` Audit Log Pollution & Mocking Fix

### The Problem
The requirement for `audit.py` stated:
> *"log_decision writes a valid JSON line with all required keys (use a temporary directory, do not touch the real log)."*
However, in `agents/coordinator.py`, whenever a fallback occurs (e.g., garbage text or unknown agent), `route()` internally calls `log_decision(...)` to record that fallback.
When running `test_garbage_reply_triggers_fallback` and `test_unknown_agent_triggers_fallback`, `route()` executed and appended two test fallback entries to the actual production log at `logs/audit.jsonl`.

### The Fix
We added an `autouse=True` fixture to `tests/test_coordinator.py` to intercept `coordinator.log_decision`:
```python
@pytest.fixture(autouse=True)
def mock_coordinator_audit(monkeypatch):
    """
    Mock audit log_decision during coordinator tests.
    WHAT: Intercepts audit logging calls from route().
    WHY: Prevents test runs from polluting the production audit log file.
    """
    monkeypatch.setattr(coordinator, "log_decision", lambda *args, **kwargs: None)
```

### Honest Verification: Were Any Assertions Weakened?
**No assertions were weakened in any way.**
Here is the side-by-side comparison of the test functions before and after the edit:

#### `test_valid_json_routing`:
- **Original Assertion**:
  ```python
  assert decision["next_agent"] == "anomaly"
  assert decision["reason"] == "Drift detected in consumption."
  ```
- **Current Assertion**: Exactly identical.

#### `test_markdown_and_think_tag_cleaning`:
- **Original Assertion**:
  ```python
  assert decision["next_agent"] == "anomaly"
  assert decision["reason"] == "Upward trend requires anomaly model."
  ```
- **Current Assertion**: Exactly identical.

#### `test_garbage_reply_triggers_fallback`:
- **Original Assertion**:
  ```python
  assert decision["next_agent"] == "anomaly"
  assert decision["reason"] == "fallback: unparseable model output"
  ```
- **Current Assertion**: Exactly identical.

#### `test_unknown_agent_triggers_fallback`:
- **Original Assertion**:
  ```python
  assert decision["next_agent"] == "anomaly"
  assert decision["reason"] == "fallback: unparseable model output"
  ```
- **Current Assertion**: Exactly identical.

The only addition was the isolation fixture so that running `pytest` never writes to `logs/audit.jsonl`.

---

## 4. Folder Reorganization and Relative Path Fixes

### The Problem
When moving the codebase into `M0/m0_coding_work/` while keeping `.venv` at the workspace root, several files relied on relative paths anchored to the current working directory (e.g. `data/sample_telemetry.csv` and `logs/audit.jsonl`). If executed from a parent folder, these relative paths resolved incorrectly.

### The Fix
Updated all file paths in `config.py`, `audit.py`, `data/generate_sample.py`, and `main.py` to use `pathlib.Path(__file__).resolve().parent`:
- In `config.py`: `ENV_PATH = Path(__file__).resolve().parent / ".env"`
- In `audit.py`: `DEFAULT_LOG_PATH = str(Path(__file__).resolve().parent / "logs" / "audit.jsonl")`
- In `data/generate_sample.py`: `DEFAULT_DATA_PATH = str(Path(__file__).resolve().parent / "sample_telemetry.csv")`
- In `main.py`: `DEFAULT_CSV_PATH = str(Path(__file__).resolve().parent / "data" / "sample_telemetry.csv")`

All files remain strictly under 120 lines and can now be executed reliably from any directory.
