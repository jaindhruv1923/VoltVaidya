# VoltVaidya ("Electricity Doctor")

A local-first multi-agent system designed for Indian households. VoltVaidya monitors appliance power data, detects early degradation, explains issues in plain language using appliance manuals, gates every recommendation behind a safety guardrail (avoiding false alarms), reschedules heavy usage under time-of-use (ToU) electricity tariffs, and maintains an immutable audit log.

All inference runs on-device using a local LLM via Ollama (`qwen3:4b`), keeping household energy data strictly private.

---

## Milestone 0: Project Scaffold & Coordinator Agent

In Milestone 0, we establish the system foundation and the **Coordinator Agent**:
- **Scaffold**: Modular agent architecture, configuration management, synthetic telemetry generation, and JSONL audit logging.
- **Coordinator Agent**: Powered by Google ADK (`LlmAgent`) and LiteLLM (`ollama_chat/qwen3:4b`). Evaluates statistical telemetry summaries and selects the next specialist agent without diagnosing issues directly.
- **Robust Fail-Safe**: Strips reasoning tags (`<think>`) and markdown fences, falling back safely to the Anomaly agent if the LLM output is unparseable or unrecognized.

---

## Workspace Layout

```text
agents/
  __init__.py
  coordinator.py      # ADK LlmAgent router with fail-safe JSON parsing
  anomaly_agent.py    # Stub for Milestone 1 anomaly detection
  rag_agent.py        # Stub for Milestone 2 appliance manual RAG
  guardrail_agent.py  # Stub for Milestone 3 safety guardrail
  scheduler_agent.py  # Stub for Milestone 4 tariff optimizer
  reporting_agent.py  # Stub for Milestone 5 reporting
tools/
  README.md           # Documentation of planned specialist tools
data/
  generate_sample.py  # Synthetic split-AC telemetry generator (200 readings)
  sample_telemetry.csv# 15-minute telemetry with degradation drift in last 40 rows
logs/
  audit.jsonl         # Append-only JSON lines recording routing decisions
tests/
  test_summary.py     # Verifies statistical baseline and trend calculations
  test_audit_log.py   # Verifies JSONL audit log format and schema
  test_coordinator.py # Unit tests for coordinator parsing, mocking LLM
config.py             # Loads .env configurations (OLLAMA_MODEL, OLLAMA_API_BASE)
telemetry.py          # Builds statistical summary from raw CSV power readings
audit.py              # Appends decision records to logs/audit.jsonl
main.py               # End-to-end execution pipeline
requirements.txt      # Minimal pinned dependencies
.env.example          # Environment variable template
.gitignore            # Standard ignores (logs/, .venv/, caches)
README.md             # Project documentation and viva guide
```

---

## Setup and Execution (Windows PowerShell)

### 1. Create and Activate Virtual Environment
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 3. Generate Sample Telemetry Data
```powershell
python data/generate_sample.py
```

### 4. Run Automated Tests
Tests run offline without requiring Ollama:
```powershell
pytest -v
```

### 5. Run the End-to-End Pipeline
Ensure Ollama is running (`ollama serve` and `ollama pull qwen3:4b`):
```powershell
python main.py
```

---

## Viva Preparation Guide

### Reading Order
1. **`telemetry.py`**: Start here to see how raw 15-minute sensor data is transformed into baseline, recent mean, and trend features.
2. **`agents/coordinator.py`**: See how the Google ADK `LlmAgent` and LiteLLM wrapper query local Ollama and sanitize the JSON output.
3. **`audit.py`**: Understand how accountability is preserved via append-only JSONL logging.
4. **`main.py`**: See how the pipeline brings data, agent, and logging together.

### The Two Most Important Files for Viva
1. **`agents/coordinator.py`**: Demonstrates the core multi-agent routing concept, system prompt constraints, and defensive parsing against LLM irregularities (`<think>` blocks, markdown fences, hallucinated names).
2. **`telemetry.py`**: Demonstrates domain feature engineering for energy analytics (160-row baseline vs. 40-row recent drift detection).

### How the Coordinator Works (10-Line Explanation)
1. Ingests a structured summary containing mean wattage, baseline mean, recent mean, percentage drift, and trend direction.
2. Formats this statistical summary into a user prompt without doing any diagnostics itself.
3. Initializes an ADK `LlmAgent` routed through `google.adk.models.lite_llm.LiteLlm` targeting `ollama_chat/qwen3:4b`.
4. The system prompt instructs the agent to act strictly as a router picking one of five specialists: `anomaly`, `rag`, `guardrail`, `scheduler`, or `reporting`.
5. Prompts the local model to respond strictly in JSON: `{"next_agent": "<name>", "reason": "<sentence>"}`.
6. The isolated `call_llm` function executes the agent within an ADK `Runner` and `InMemorySessionService`.
7. `parse_routing_response` strips reasoning tags (`<think>`) and markdown backticks before extracting the JSON payload.
8. Validates that the selected agent is in the allowed whitelist of specialists.
9. If JSON parsing fails or an invalid agent is returned, it safely defaults to the `anomaly` agent and flags `used_fallback=True`.
10. The routing choice and rationale are appended to `logs/audit.jsonl` to ensure full traceability.
