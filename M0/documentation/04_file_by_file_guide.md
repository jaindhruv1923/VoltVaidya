# 04 - File-by-File Guide: `m0_coding_work/`

This guide explains every file in `M0/m0_coding_work/`, its technical purpose, key functions, input/output data, and architectural connections.

---

## Recommended Viva Reading Order

1. **`telemetry.py`**: Understand how numeric time-series data is converted into statistical features.
2. **`agents/coordinator.py`**: Core routing agent, ADK setup, LiteLLM integration, and parsing logic.
3. **`audit.py`**: Immutable logging for regulatory transparency and system traceability.
4. **`main.py`**: End-to-end integration showing how all components execute together.
5. **`tests/test_coordinator.py`**: How the coordinator's edge cases are tested without an LLM.
6. **`config.py`**: Configuration loading and environment variable management.

---

## Source Code Files

### 1. `config.py`
- **Purpose**: Loads environment variables and exposes configuration constants.
- **Key Lines/Variables**:
  - `load_dotenv(dotenv_path=ENV_PATH)`: Loads `.env` file relative to `config.py`.
  - `OLLAMA_MODEL`: Model identifier string (default: `"qwen3:4b"`).
  - `OLLAMA_API_BASE`: Local daemon endpoint (default: `"http://localhost:11434"`).
  - `os.environ["OLLAMA_API_BASE"] = OLLAMA_API_BASE`: Synchronizes with OS environment so LiteLLM detects the base URL automatically.
- **Inputs**: `.env` file.
- **Outputs**: Exported Python constants.
- **Connections**: Imported by `agents/coordinator.py` and `main.py`.

### 2. `telemetry.py`
- **Purpose**: Statistical feature extraction from raw power consumption CSV files.
- **Key Functions**:
  - `build_summary(csv_path: str) -> dict`: Reads CSV using `pandas`, slices first 160 rows as baseline and last 40 rows as recent window, calculates percentage change and trend.
- **Inputs**: Path to CSV file containing `timestamp` and `watts` columns.
- **Outputs**: Dictionary with keys: `n_rows`, `mean_watts`, `std_watts`, `baseline_mean_watts`, `recent_mean_watts`, `pct_change`, `trend`.
- **Connections**: Ingests data from `data/sample_telemetry.csv`; called by `main.py` and tested by `tests/test_summary.py`.

### 3. `audit.py`
- **Purpose**: Provides persistent, append-only JSONL audit logging for agent decisions.
- **Key Functions**:
  - `log_decision(input_summary, chosen_agent, reason, used_fallback=False, log_path=DEFAULT_LOG_PATH) -> dict`: Creates directories if missing, serializes payload with UTC ISO timestamp, appends JSON line to file.
- **Inputs**: Telemetry summary dict, agent name string, reason string, optional boolean flag.
- **Outputs**: Serialized log record dictionary.
- **Connections**: Appends to `logs/audit.jsonl`; called by `agents/coordinator.py` and `main.py`; tested by `tests/test_audit_log.py`.

### 4. `main.py`
- **Purpose**: Application CLI entry point orchestrating the end-to-end M0 pipeline.
- **Key Functions**:
  - `run_pipeline(csv_path: str = DEFAULT_CSV_PATH) -> None`: Checks if data exists, extracts summary, queries Coordinator agent, logs decisions, and catches Ollama connection failures with friendly tips.
- **Inputs**: `data/sample_telemetry.csv`.
- **Outputs**: Formatted console output; entry appended to `logs/audit.jsonl`.
- **Connections**: Glues `telemetry.py`, `agents/coordinator.py`, `audit.py`, and `config.py` together.

### 5. `agents/coordinator.py`
- **Purpose**: Central routing agent using Google ADK and LiteLLM to dispatch tasks to specialists.
- **Key Functions**:
  - `get_coordinator_agent()`: Instantiates `google.adk.agents.LlmAgent` configured with `google.adk.models.lite_llm.LiteLlm`.
  - `call_llm(prompt: str) -> str`: Executes the agent inside ADK's `Runner` with `InMemorySessionService`, streaming events and returning final text.
  - `parse_routing_response(raw_text: str) -> tuple[dict, bool]`: Strips `<think>` tags and markdown backticks, parses JSON, verifies against `ALLOWED_AGENTS`, and falls back to anomaly if unparseable.
  - `route(summary: dict) -> dict`: Public routing API calling `call_llm`, parsing, and logging fallbacks.
- **Inputs**: Telemetry summary dictionary.
- **Outputs**: Routing decision dict: `{"next_agent": "<name>", "reason": "<sentence>"}`.
- **Connections**: Queries local Ollama; coordinates specialist stubs; logged by `audit.py`.

### 6. `agents/__init__.py`
- **Purpose**: Marks `agents` directory as an importable Python package.

### 7. Specialist Stub Agents
- `agents/anomaly_agent.py`: Exposes `run(payload) -> {"agent": "anomaly", "status": "stub", ...}`.
- `agents/rag_agent.py`: Exposes `run(payload) -> {"agent": "rag", "status": "stub", ...}`.
- `agents/guardrail_agent.py`: Exposes `run(payload) -> {"agent": "guardrail", "status": "stub", ...}`.
- `agents/scheduler_agent.py`: Exposes `run(payload) -> {"agent": "scheduler", "status": "stub", ...}`.
- `agents/reporting_agent.py`: Exposes `run(payload) -> {"agent": "reporting", "status": "stub", ...}`.
- **Connections**: Named in `coordinator.ALLOWED_AGENTS`. Fully implemented in subsequent milestones.

---

## Data and Tools Files

### 8. `data/generate_sample.py`
- **Purpose**: Generates reproducible synthetic split-AC power consumption data.
- **Key Functions**:
  - `generate_telemetry_data(n_rows=200, seed=42) -> pd.DataFrame`: Simulates 160 baseline readings (~1200 W) and 40 drifting readings (~1380 W).
  - `save_sample_data(output_path) -> str`: Saves DataFrame to CSV.
- **Outputs**: `data/sample_telemetry.csv`.

### 9. `data/sample_telemetry.csv`
- **Purpose**: 200 rows of 15-minute split-AC wattage readings used as benchmark telemetry data.

### 10. `tools/README.md`
- **Purpose**: Documents the planned specialist tools (Telemetry reader, Anomaly model, RAG retriever, Tariff optimizer).

---

## Test Suite Files

### 11. `tests/test_summary.py`
- **Purpose**: Unit tests for `telemetry.build_summary`.
- **Verifies**: Trend is `"rising"`, `pct_change` is between 10% and 20%, and all schema keys exist.

### 12. `tests/test_audit_log.py`
- **Purpose**: Unit tests for `audit.log_decision`.
- **Verifies**: Appends valid JSON line, correct keys, ISO timestamp, in an isolated `tmp_path`.

### 13. `tests/test_coordinator.py`
- **Purpose**: Unit tests for Coordinator routing logic with a mocked `call_llm`.
- **Verifies**:
  - Clean JSON parsing.
  - Stripping `<think>` tags and markdown fences.
  - Safe fallback on garbage text.
  - Safe fallback on unknown agent names.

---

## Configuration and Environment Files

### 14. `requirements.txt`
- **Purpose**: Pinned minimal dependency list (`google-adk`, `litellm`, `pandas`, `pytest`, `python-dotenv`).

### 15. `pytest.ini`
- **Purpose**: Sets `pythonpath = .` so pytest automatically discovers local modules.

### 16. `.env` and `.env.example`
- **Purpose**: Configuration file and template containing `OLLAMA_MODEL=qwen3:4b` and `OLLAMA_API_BASE=http://localhost:11434`.

### 17. `.gitignore`
- **Purpose**: Prevents `.venv`, `logs/`, caches, and `.env` from being committed to version control.

### 18. `README.md`
- **Purpose**: Quick overview and viva summary located inside the code directory.
