# VoltVaidya Milestone 0 Documentation Index

## 5-Line Summary of M0
VoltVaidya Milestone 0 establishes the foundation and Coordinator Agent of a local-first multi-agent energy management system for Indian households.
It ingests 200-reading split-AC wattage telemetry, detects statistical power drift (15% rise), and passes summary metrics to an ADK-powered Coordinator agent using a local Ollama model (`qwen3:4b`).
The Coordinator evaluates the telemetry and chooses the next specialist agent (`anomaly`) adhering strictly to a JSON contract.
Defensive parsing cleans `<think>` tags and markdown code blocks, falling back safely to the anomaly agent on unparseable outputs.
Every routing decision is permanently recorded in an append-only JSONL audit log, fully verified by automated unit tests running offline.

---

## Documentation Contents

1. [01_project_overview.md](file:///c:/Users/jaind/Desktop/Projects/VoltVaidya/M0/documentation/01_project_overview.md) - Problem statement, motivation, privacy, multi-agent architecture, and planned milestones (M0–M9).
2. [02_what_was_built_in_M0.md](file:///c:/Users/jaind/Desktop/Projects/VoltVaidya/M0/documentation/02_what_was_built_in_M0.md) - Exact M0 deliverables (real vs stub) and verified execution logs.
3. [03_architecture_and_data_flow.md](file:///c:/Users/jaind/Desktop/Projects/VoltVaidya/M0/documentation/03_architecture_and_data_flow.md) - Pipeline diagram, data transformations, JSON contract, and parsing logic.
4. [04_file_by_file_guide.md](file:///c:/Users/jaind/Desktop/Projects/VoltVaidya/M0/documentation/04_file_by_file_guide.md) - Purpose, functions, inputs, outputs, and connections for every file.
5. [05_how_to_setup_and_run.md](file:///c:/Users/jaind/Desktop/Projects/VoltVaidya/M0/documentation/05_how_to_setup_and_run.md) - Step-by-step setup on Windows, dependencies, and troubleshooting.
6. [06_decisions_and_why.md](file:///c:/Users/jaind/Desktop/Projects/VoltVaidya/M0/documentation/06_decisions_and_why.md) - Rationale behind ADK, LiteLLM, Ollama, JSONL audit logs, and test isolation.
7. [07_testing.md](file:///c:/Users/jaind/Desktop/Projects/VoltVaidya/M0/documentation/07_testing.md) - Test suite breakdown, coverage, what is tested, and what is excluded.
8. [08_problems_and_fixes_log.md](file:///c:/Users/jaind/Desktop/Projects/VoltVaidya/M0/documentation/08_problems_and_fixes_log.md) - Detailed log of real issues encountered during development and their resolutions.
9. [09_limitations_and_honest_notes.md](file:///c:/Users/jaind/Desktop/Projects/VoltVaidya/M0/documentation/09_limitations_and_honest_notes.md) - Current limitations, future gaps, and AI attribution notes.
10. [10_viva_prep.md](file:///c:/Users/jaind/Desktop/Projects/VoltVaidya/M0/documentation/10_viva_prep.md) - 12 high-probability viva exam questions with direct, code-backed answers.
11. [11_next_steps.md](file:///c:/Users/jaind/Desktop/Projects/VoltVaidya/M0/documentation/11_next_steps.md) - Roadmap for M1 (Telemetry data layer) and M2 (Anomaly Detection Agent).

---

## Workspace Directory Structure

```text
VoltVaidya/
│
├── .venv/                         # Shared Python virtual environment (workspace root)
│
├── M0/
│   ├── documentation/             # Detailed technical documentation for viva prep
│   │   ├── 00_README.md
│   │   ├── 01_project_overview.md
│   │   ├── 02_what_was_built_in_M0.md
│   │   ├── 03_architecture_and_data_flow.md
│   │   ├── 04_file_by_file_guide.md
│   │   ├── 05_how_to_setup_and_run.md
│   │   ├── 06_decisions_and_why.md
│   │   ├── 07_testing.md
│   │   ├── 08_problems_and_fixes_log.md
│   │   ├── 09_limitations_and_honest_notes.md
│   │   ├── 10_viva_prep.md
│   │   └── 11_next_steps.md
│   │
│   └── m0_coding_work/            # Verified Milestone 0 source code
│       ├── agents/
│       │   ├── __init__.py
│       │   ├── coordinator.py     # ADK LlmAgent router with fail-safe parsing
│       │   ├── anomaly_agent.py   # Stub (M1/M2)
│       │   ├── rag_agent.py       # Stub (M3)
│       │   ├── guardrail_agent.py # Stub (M4)
│       │   ├── scheduler_agent.py # Stub (M5)
│       │   └── reporting_agent.py # Stub (M6)
│       ├── tools/
│       │   └── README.md          # Planned tool definitions
│       ├── data/
│       │   ├── generate_sample.py # Synthetic 200-reading generator
│       │   └── sample_telemetry.csv # 15-min wattage with 15% upward drift
│       ├── logs/
│       │   └── audit.jsonl        # Append-only routing audit log
│       ├── tests/
│       │   ├── test_summary.py    # Baseline & trend tests
│       │   ├── test_audit_log.py  # JSONL schema & persistence tests
│       │   └── test_coordinator.py# Router, cleaning, and fallback tests (mocked LLM)
│       ├── config.py              # Environment variable loader
│       ├── telemetry.py           # Statistical summary builder
│       ├── audit.py               # JSONL decision logger
│       ├── main.py                # End-to-end execution pipeline
│       ├── requirements.txt       # Minimal pinned dependencies (5 libraries)
│       ├── pytest.ini             # Test discovery and pythonpath configuration
│       ├── .env                   # Local configuration (Ollama host & model)
│       ├── .env.example           # Configuration template
│       ├── .gitignore             # Workspace ignores (.venv, logs, caches)
│       └── README.md              # Project overview & viva cheat sheet
```
