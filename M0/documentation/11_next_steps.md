# 11 - Next Steps: Milestones M1 & M2

This document outlines the roadmap for the upcoming milestones and details how Milestone 0 assets will be reused.

---

## Milestone 1: Data Ingestion & Streaming Layer

### Goals
1. **Multi-Appliance Telemetry Support**: Extend data schemas beyond split-ACs to include refrigerators, water heaters (geysers), and washing machines.
2. **Streaming & Buffering**: Ingest simulated real-time telemetry streams (e.g., via SQLite, CSV append loops, or local MQTT broker) rather than static batch CSV files.
3. **Missing Value Handling**: Handle dropped sensor readings, negative power spikes, and power-factor corrections.

### Code Reused from M0:
- `telemetry.build_summary()`: Reused as the core statistical feature extractor for rolling window streams.
- `data/generate_sample.py`: Expanded with multi-device degradation signatures (e.g., refrigerator defrost cycle drift, geyser thermostat failure).

---

## Milestone 2: Anomaly Detection Agent (`anomaly_agent.py`)

### Goals
1. **Replace the Stub**: Transform `agents/anomaly_agent.py` from a placeholder returning `{"status": "stub"}` into an operational statistical detection agent.
2. **Detection Algorithms**:
   - **Rolling Z-Score**: Flag sudden power spikes.
   - **Linear Drift Detection**: Quantify compressor degradation over multiple operational days.
   - **Cycle Frequency Analysis**: Detect short-cycling in refrigeration and AC compressors.
3. **Structured Anomaly Payload**:
   The agent will return a standardized diagnostic payload:
   ```json
   {
     "agent": "anomaly",
     "anomaly_detected": true,
     "severity": "moderate",
     "degradation_pct": 15.07,
     "recommended_next": "rag"
   }
   ```

### Code Reused from M0:
- `agents/coordinator.py`: The Coordinator will receive the anomaly output and decide whether to route to the RAG Diagnostic agent (`rag`) or directly to Reporting (`reporting`).
- `audit.py`: Used to log the anomaly classification and severity score.

---

## Technical Summary of Reusable Assets from M0

| M0 Asset | Reusability in M1–M9 |
| :--- | :--- |
| **`agents/coordinator.py`** | Primary routing hub for all future specialist agents. |
| **`telemetry.py`** | Core numerical feature extractor for telemetry summaries. |
| **`audit.py`** | Universal audit logger for all multi-agent handoffs. |
| **`config.py`** | Central configuration for models and local endpoints. |
| **`pytest.ini` & `tests/`** | Foundation for continuous automated testing across all milestones. |
