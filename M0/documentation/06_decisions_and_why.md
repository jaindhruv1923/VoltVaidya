# 06 - Architecture Decisions and Rationale

This document details every major architectural and implementation choice made in Milestone 0, explaining the problem addressed and the technical rationale for viva discussion.

---

## 1. Choice of Agent Framework: Google ADK (`google-adk`)
- **Decision**: Use Google's Agent Development Kit (`google.adk.agents.LlmAgent`, `Runner`, `InMemorySessionService`).
- **Why**:
  - Code-first, enterprise-grade architecture with native multi-agent orchestration and session management.
  - Native streaming of event objects (`runner.run_async`) and clear separation between agent definitions, session memory, and runners.
  - Enables easy transition to multi-turn conversation and tool calling in later milestones.

---

## 2. Using LiteLLM Wrapper (`google.adk.models.lite_llm.LiteLlm`)
- **Decision**: Wrap the model using ADK's `LiteLlm` connector with model string `"ollama_chat/qwen3:4b"`.
- **Why**:
  - ADK natively defaults to Gemini cloud endpoints. LiteLLM acts as an open, standardized bridge connecting ADK agents to 100+ alternative providers, including local inference engines like Ollama.
  - Allows zero-cost, fully offline local inference with standard OpenAI-compatible and Ollama protocols.

---

## 3. Choice of Model: `qwen3:4b` via Ollama
- **Decision**: Target the local 4-billion parameter Qwen model (`qwen3:4b`) served by Ollama at `http://localhost:11434`.
- **Why**:
  - **Privacy**: Household energy consumption profiles are sensitive personal data; local execution guarantees that data never leaves the home.
  - **Hardware Footprint**: A 4B model comfortably runs on consumer hardware (laptops with 8GB-16GB RAM or entry-level GPUs) with low latency.
  - **Reasoning Capability**: Strong structured JSON and instruction-following capability compared to older 2B/3B models.

---

## 4. Synthetic Data Generation First (`generate_sample.py`)
- **Decision**: Generate synthetic split-AC wattage data (200 readings, 15% drift in last 40 readings, fixed seed 42) rather than waiting for physical hardware sensors.
- **Why**:
  - Establishes a known, reproducible ground truth.
  - Enables automated testing of baseline drift detection without dependency on physical smart plugs or noisy hardware.
  - Simplifies testing and demonstration during viva evaluation.

---

## 5. Strict JSON-Only Contract
- **Decision**: Force the coordinator to reply with ONLY: `{"next_agent": "<one of five>", "reason": "<sentence>"}`.
- **Why**:
  - Free-form natural language outputs are non-deterministic and difficult to route programmatically.
  - Eliminates conversational chatter ("Sure, let me help you with that..."), making agent coordination deterministic and fast.

---

## 6. Defensive Cleaning and Anomaly Fallback
- **Decision**: Strip `<think>` reasoning tags and markdown code blocks before parsing; on any parsing failure or unrecognized agent, fall back to `{"next_agent": "anomaly", "reason": "fallback: unparseable model output"}` and log the fallback.
- **Why**:
  - Local reasoning models frequently output internal thought chains or markdown wrappers that break standard `json.loads()`.
  - **Fail-Safe Principle**: In a home appliance management system, when in doubt or when an unexpected signal occurs, inspecting for anomalies is the safest default action. It guarantees the pipeline never crashes.

---

## 7. Audit Log as JSONL (`logs/audit.jsonl`)
- **Decision**: Record all routing decisions in append-only JSON Lines format.
- **Why**:
  - **Append-Only**: Each entry is an atomic write, preventing corruption if the process terminates unexpectedly.
  - **Machine-Readable**: Every line is valid JSON, easy to parse with Python, jq, or analytics dashboards.
  - **Regulatory Compliance**: Home energy recommendations affecting appliance warranties or user spending require transparent, auditable decision trails.

---

## 8. Isolated `call_llm()` for Mock Testing
- **Decision**: Isolate the LLM invocation into a single small function: `call_llm(prompt: str) -> str`.
- **Why**:
  - Decouples business routing logic from the external model provider.
  - Allows unit tests (`tests/test_coordinator.py`) to mock LLM responses with `monkeypatch`, achieving 100% test coverage in under 1 second without running Ollama.

---

## 9. Virtual Environment at Workspace Root (`VoltVaidya/.venv`)
- **Decision**: Keep `.venv` at the workspace root rather than duplicating it inside `M0/m0_coding_work`.
- **Why**:
  - A single, centralized virtual environment can be reused across all future milestones (M0, M1, M2...) without wasting gigabytes of disk space re-installing heavy packages like pandas and torch.

---

## 10. Flat Module Layout with `pytest.ini` `pythonpath = .`
- **Decision**: Maintain simple top-level modules (`config.py`, `telemetry.py`, `audit.py`) with `pythonpath = .` in `pytest.ini`.
- **Why**:
  - Avoids over-engineering deeply nested package hierarchies for an undergraduate course milestone.
  - Keeps files immediately accessible and explainable in a viva exam.
