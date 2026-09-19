# 02 - What Was Built in Milestone 0

## Overview of Implemented Components

In Milestone 0, we constructed the complete foundation of VoltVaidya. The project distinguishes between **fully functional operational code** and **clearly designated interface stubs**.

---

## What is Real and Fully Operational

### 1. The Coordinator Agent (`agents/coordinator.py`)
- Configured using **Google ADK** (`google.adk.agents.LlmAgent`).
- Bridges to local Ollama via ADK's **LiteLLM connector** (`google.adk.models.lite_llm.LiteLlm`) targeting model `"ollama_chat/qwen3:4b"`.
- Executes inside ADK's `Runner` with `InMemorySessionService`.
- Enforces strict JSON contracts: `{"next_agent": "<agent>", "reason": "<sentence>"}`.
- Sanitizes raw LLM output against `<think>` tags and markdown code blocks.
- Validates agents against an allowed whitelist: `anomaly`, `rag`, `guardrail`, `scheduler`, `reporting`.
- Employs deterministic fallback to `anomaly` agent if output is unparseable or unrecognized.
- Isolates LLM execution in `call_llm(prompt)` so the agent can be tested offline without Ollama running.

### 2. Telemetry Statistical Engine (`telemetry.py`)
- Reads raw CSV power readings using `pandas`.
- Splits 200 time-series readings into:
  - **Baseline window**: First 160 readings (representing initial calibrated operation, ~1200 W).
  - **Recent window**: Last 40 readings (representing recent operation, ~1380 W).
- Calculates: `n_rows`, `mean_watts`, `std_watts`, `baseline_mean_watts`, `recent_mean_watts`, `pct_change`, and `trend` (`"rising"`, `"falling"`, or `"stable"` using a ±5% threshold).

### 3. Synthetic Data Generator (`data/generate_sample.py`)
- Uses Python `random` with a fixed seed (`seed=42`) for 100% reproducible test fixtures.
- Generates 200 rows of 15-minute split-AC wattage readings starting `2026-09-01 00:00:00`.
- Injects a linear drift in the final 40 readings, producing an average ending ~15% higher than baseline.
- Persists to `data/sample_telemetry.csv`.

### 4. Audit Logger (`audit.py`)
- Appends immutable decision records to `logs/audit.jsonl`.
- Records: ISO 8601 UTC timestamp, input telemetry summary, selected agent, rationale, and whether a fallback was triggered.
- Auto-creates parent directory if absent.

### 5. Central Configuration (`config.py`)
- Loads environment variables from `.env` using `python-dotenv`.
- Exposes `OLLAMA_MODEL` (default: `"qwen3:4b"`) and `OLLAMA_API_BASE` (default: `"http://localhost:11434"`).
- Automatically sets `os.environ["OLLAMA_API_BASE"]` to ensure LiteLLM detects the endpoint.

### 6. End-to-End Orchestrator (`main.py`)
- Chains the pipeline: Ingests CSV → Builds summary → Routes via Coordinator → Logs decision → Formats terminal output.
- Intercepts connection errors gracefully if Ollama is offline, instructing the user how to start Ollama instead of dumping an unhandled stack trace.

### 7. Automated Test Suite (`tests/`)
- `tests/test_summary.py`: Validates baseline windowing, percentage change (10% to 20%), and "rising" trend classification.
- `tests/test_audit_log.py`: Validates JSONL writing, valid JSON syntax, and presence of all required audit keys in a temporary directory.
- `tests/test_coordinator.py`: Mocks `call_llm` to test:
  1. Clean JSON response routing.
  2. Stripping markdown fences and `<think>` reasoning tags.
  3. Safe fallback on garbage text.
  4. Safe fallback on unrecognized/hallucinated agent names.

---

## What is Currently a Stub

To prevent premature over-engineering, the five specialist agents are implemented as pure interface stubs:

| Stub Agent File | Returned Payload | Planned Milestone |
| :--- | :--- | :--- |
| `agents/anomaly_agent.py` | `{"agent": "anomaly", "status": "stub", "note": "not implemented yet"}` | M2 (Anomaly Detection) |
| `agents/rag_agent.py` | `{"agent": "rag", "status": "stub", "note": "not implemented yet"}` | M3 (RAG Diagnostics) |
| `agents/guardrail_agent.py`| `{"agent": "guardrail", "status": "stub", "note": "not implemented yet"}` | M4 (Safety Guardrail) |
| `agents/scheduler_agent.py`| `{"agent": "scheduler", "status": "stub", "note": "not implemented yet"}` | M5 (Tariff Optimizer) |
| `agents/reporting_agent.py`| `{"agent": "reporting", "status": "stub", "note": "not implemented yet"}` | M6 (Reporting Agent) |

Each stub exposes a single function `run(payload: dict) -> dict`, establishing the callable boundary for subsequent milestones.

---

## Real Execution Results (Step 2 Verification)

### 1. Pytest Test Results
Command: `..\..\.venv\Scripts\pytest -v` (run from `M0/m0_coding_work`):
```text
============================= test session starts =============================
platform win32 -- Python 3.14.7, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\jaind\Desktop\Projects\VoltVaidya\.venv\Scripts\python.exe
cachedir: .pytest_cache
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
**Status**: 6 passed, 0 failed.

### 2. Live Pipeline Execution (`main.py`)
Command: `..\..\.venv\Scripts\python main.py` (run from `M0/m0_coding_work` with live Ollama `qwen3:4b`):
```text
=== VoltVaidya (Electricity Doctor) ===
Reading telemetry from: C:\Users\jaind\Desktop\Projects\VoltVaidya\M0\m0_coding_work\data\sample_telemetry.csv

--- Telemetry Summary ---
Total Readings     : 200
Overall Mean       : 1235.21 W (std: 88.46 W)
Baseline (first 160): 1199.08 W
Recent (last 40)   : 1379.74 W
Percentage Change  : 15.07%
Calculated Trend   : RISING

Consulting Coordinator Agent...

--- Coordinator Routing Decision ---
Next Specialist Agent : anomaly
Routing Rationale     : Trend is rising and not stable, requiring initial anomaly check.
Decision logged to    : logs/audit.jsonl
```

### 3. Resulting Audit Log Entry (`logs/audit.jsonl`)
File created and populated directly by `main.py`:
```json
{"timestamp": "2026-09-19T09:48:56.995931+00:00", "input_summary": {"n_rows": 200, "mean_watts": 1235.21, "std_watts": 88.46, "recent_mean_watts": 1379.74, "baseline_mean_watts": 1199.08, "pct_change": 15.07, "trend": "rising"}, "chosen_agent": "anomaly", "reason": "Trend is rising and not stable, requiring initial anomaly check.", "used_fallback": false}
```
