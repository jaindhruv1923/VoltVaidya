# 09 - Limitations and Honest Engineering Notes

Being transparent about what an initial milestone accomplishes—and what it deliberately leaves for later—is critical for an academic viva. This document outlines the real boundaries of Milestone 0.

---

## What M0 Does NOT Do Yet

### 1. Specialist Agents are Placeholder Stubs
In M0, the specialist agents (`anomaly_agent.py`, `rag_agent.py`, `guardrail_agent.py`, `scheduler_agent.py`, `reporting_agent.py`) are only interface stubs. They return:
```python
{"agent": "<name>", "status": "stub", "note": "not implemented yet"}
```
There is no actual anomaly scoring, no manual retrieval, no guardrail check, and no tariff math executed yet.

### 2. Synthetic Data Only
The telemetry data is synthetically produced by `generate_sample.py` (200 readings with linear mathematical drift) rather than collected from live smart plugs (Shelly, Tuya, or Sonoff). Real-world electrical noise (voltage sags, power factor variations, variable compressor cycling) is not yet modeled.

### 3. Routing is Single-Turn
Currently, the pipeline executes a single routing step: Telemetry → Coordinator → Next Agent. It does not yet implement a full multi-turn conversational loop where the specialist responds and the coordinator re-routes to a third agent (planned for Milestone 7).

### 4. Small Model Idiosyncrasies
The system runs on `qwen3:4b`. While 4B models are fast, private, and efficient, they are prone to output formatting quirks such as injecting `<think>` reasoning tags or wrapping JSON in markdown code fences. Our defensive parser resolves this, but larger models or more extensive prompt conditioning will be needed as tasks grow more complex.

---

## AI Assistance Disclosure

As required by university academic integrity guidelines:

1. **Prompt Engineering & Formulation**: The initial system requirements, milestone specifications, and testing criteria were drafted and refined by the student using a **Claude chat assistant**.
2. **Code Generation & Scaffolding**: The source files, ADK integration, test fixtures, and documentation were generated in pair-programming mode using **Antigravity (powered by Gemini)**.
3. **Verification & Audit**: Every line of code, test assertion, and execution log was manually inspected, run, and verified by the student in their local Windows Python virtual environment.

---

## Student Review & Sign-Off

- **Student Name**: `[Enter Your Name Here]`
- **Course / Module**: Agentic AI (University Coursework)
- **Review Date**: September 19, 2026
- **Student Notes / Viva Reflection**:
  > `[Enter your personal observations or reflections on running M0 here]`
