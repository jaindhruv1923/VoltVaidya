# 01 - Project Overview: VoltVaidya

## What is VoltVaidya?
**VoltVaidya** ("electricity doctor" in Sanskrit/Hindi) is an intelligent, privacy-preserving energy management assistant designed specifically for Indian residential households.
It ingests raw electrical power readings (wattage) from household smart plugs or smart meters, identifies subtle patterns of appliance degradation (e.g., a split-AC compressor clogging or losing refrigerant), correlates power anomalies with official appliance operating manuals, validates recommendations against strict safety guardrails, reschedules appliance runtimes under local Time-of-Use (ToU) electricity tariffs, and maintains an immutable audit trail of every automated decision.

---

## The Problem
1. **Hidden Appliance Degradation**: Heavy household appliances—most notably split air conditioners, refrigerators, and water geysers—often degrade silently before failing outright. A clogged condenser coil or leaking refrigerant forces a compressor to draw 15% to 30% more power continuously to deliver the same cooling output. Homeowners only notice when electricity bills spike or the appliance burns out.
2. **Complex Tariff Structures**: Indian state distribution companies (DISCOMs) are increasingly rolling out dynamic Time-of-Use (ToU) and peak-hour tariffs. Most homeowners lack the time or tools to manually calculate when to shift heavy loads (e.g., water geysers or washing machines) to off-peak tariff slabs.
3. **Hallucination and Alarm Fatigue**: Generic AI solutions often alarm users by recommending immediate equipment replacement when simple routine maintenance (e.g., cleaning an air filter) would solve the issue. Unverified AI recommendations can lead to unnecessary expense or physical danger.
4. **Data Privacy Concerns**: Power telemetry data reveals intimate details of household behavior—when occupants wake up, cook, take showers, leave for work, and sleep. Uploading high-frequency household power data to commercial cloud LLMs creates unacceptable surveillance and data privacy risks.

---

## Why a Multi-Agent System Instead of a Single Model?
A single monolithic LLM cannot reliably perform telemetry time-series analysis, RAG manual retrieval, tariff linear optimization, safety gating, and coordination all at once:
- **Separation of Concerns**: Machine learning statistical algorithms excel at numeric drift detection, whereas LLMs excel at synthesis, reasoning, and communication. Mixing raw numerical analysis into pure LLM prompts leads to arithmetic hallucination.
- **Independent Safety Auditing**: The Guardrail agent must act as an adversarial check against the diagnostic agent, preventing false replacement alarms before any advice reaches the user.
- **Specialized Tooling**: The Tariff Scheduler requires numerical optimization algorithms, whereas the RAG agent requires vector search over PDF service manuals.
- **Fail-Safe Operation**: If the LLM generates an unparseable response, a deterministic coordinator can immediately fall back to safe diagnostic routines without crashing the entire pipeline.

---

## Why Local LLM (Ollama)?
- **Strict Data Privacy**: All telemetry, usage summaries, and household diagnostic logs remain on the user's local machine (`http://localhost:11434`). No energy usage patterns ever leave the residence.
- **Zero API Costs**: Runs entirely on open-source weights (`qwen3:4b`), requiring no paid cloud API subscriptions.
- **Offline Resilience**: Essential appliance monitoring and energy scheduling continue functioning even during local internet outages.

---

## Planned Full Architecture
VoltVaidya is organized around six cooperative agents:
1. **Coordinator Agent**: The central dispatcher. Ingests statistical telemetry summaries and determines the next specialist agent to invoke without performing diagnoses directly.
2. **Anomaly Detection Agent**: Evaluates statistical power baselines and rolling degradation trends to detect early mechanical/electrical wear.
3. **RAG Diagnostic Agent**: Retrieves troubleshooting procedures from indexed appliance technical manuals to explain why power consumption is abnormal.
4. **Safety Guardrail Agent**: Validates proposed maintenance actions against safety policies to eliminate false "replace your appliance" panic alarms.
5. **Tariff Scheduler Agent**: Evaluates DISCOM time-of-use tariff slabs to compute cost-optimal appliance rescheduling windows.
6. **Reporting Agent**: Generates clear, plain-language household notifications and energy-saving summaries for the homeowner.

---

## Roadmap: Milestones M0 to M9

| Milestone | Title | Scope | Status |
| :--- | :--- | :--- | :--- |
| **M0** | **Project Scaffold & Coordinator** | Workspace layout, synthetic telemetry, summary builder, ADK Coordinator router, fallback logic, audit logging, offline tests. | **COMPLETED & VERIFIED** |
| **M1** | **Data Ingestion & Telemetry Pipeline** | Real-time CSV streaming, parquet storage, missing data interpolation, multi-appliance schema. | Planned |
| **M2** | **Anomaly Detection Agent** | Rolling baseline statistics, z-score drift detection, degradation scoring algorithms. | Planned |
| **M3** | **RAG Diagnostic Agent** | Local vector store (ChromaDB/FAISS), PDF manual chunking, grounded explanation generation. | Planned |
| **M4** | **Safety Guardrail Agent** | Rule-based and LLM-as-a-judge validation to block destructive or unnecessary advice. | Planned |
| **M5** | **Tariff Scheduler Agent** | State tariff slab models (e.g., BESCOM/MSEDCL), time-of-use load shifting optimizer. | Planned |
| **M6** | **Reporting & Alerting Agent** | Markdown household health card, WhatsApp/email alert templates, plain-language summaries. | Planned |
| **M7** | **Multi-Agent Orchestration Loop** | End-to-end multi-turn loop passing data between all six agents with shared session state. | Planned |
| **M8** | **Hardware & Live Telemetry Test** | Integration with live smart plug API (Tuya/Shelly/Tasmota) on real household appliances. | Planned |
| **M9** | **Course Submission & Viva Prep** | Final evaluation benchmarks, performance metrics, complete viva presentation deck. | Planned |

---

## Built So Far vs. Planned

### What Is Built (M0)
- Configured Google ADK (`LlmAgent`) using `LiteLlm` pointing to local Ollama (`qwen3:4b`).
- Deterministic router with JSON contract and defensive `<think>` / markdown cleaning.
- Fail-safe fallback to `anomaly` agent on invalid model outputs.
- Append-only JSONL audit logger (`logs/audit.jsonl`).
- Statistical telemetry summary builder (mean, std, 160-reading baseline, 40-reading drift, trend).
- Reproducible synthetic telemetry generator (200 readings with 15% degradation drift).
- Complete automated pytest suite passing 100% offline.

### What Is Planned (M1–M9)
- Real ML/statistical anomaly models (currently placeholder stub).
- RAG manual vector search (currently placeholder stub).
- Safety guardrail filter (currently placeholder stub).
- Tariff optimization algorithms (currently placeholder stub).
- Multi-turn inter-agent event communication.
