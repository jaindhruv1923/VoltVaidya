# 03 - Architecture and Data Flow

## Pipeline Overview

VoltVaidya follows a modular, pipeline-oriented architecture designed to separate deterministic data crunching from probabilistic LLM reasoning.

```mermaid
flowchart TD
    A["Raw Telemetry CSV<br/>(sample_telemetry.csv)"] --> B["Statistical Engine<br/>(telemetry.build_summary)"]
    B --> C["Telemetry Summary Dict<br/>(mean, baseline, recent, pct_change, trend)"]
    C --> D["Coordinator Agent<br/>(agents.coordinator.route)"]
    D --> E["call_llm(prompt)<br/>ADK Runner + LiteLLM"]
    E --> F["Ollama Local LLM<br/>(qwen3:4b)"]
    F --> G["Raw Text Output<br/>(May include &lt;think&gt; or markdown)"]
    G --> H["parse_routing_response()"]
    H -->|Valid JSON & Whitelisted Agent| I["Routing Decision<br/>{next_agent, reason}"]
    H -->|Syntax Error / Unknown Agent| J["Fallback Decision<br/>{anomaly, fallback reason}"]
    I --> K["Audit Logger<br/>(audit.log_decision)"]
    J --> K
    K --> L["Append to logs/audit.jsonl"]
    I --> M["Terminal Display<br/>(main.py)"]
    J --> M
```

---

## Step-by-Step Data Flow

### Step 1: Telemetry Ingestion (`sample_telemetry.csv`)
- **Input**: 200 rows of timestamped split-AC wattage readings (every 15 mins).
- **Structure**:
  ```csv
  timestamp,watts
  2026-09-01 00:00:00,1218.42
  2026-09-01 00:15:00,1194.15
  ...
  ```

### Step 2: Statistical Feature Extraction (`telemetry.py`)
- The raw time series is processed deterministically using `pandas`.
- The first 160 readings establish the normal operational baseline.
- The last 40 readings represent the recent operational window.
- **Output Dict**:
  ```python
  {
      "n_rows": 200,
      "mean_watts": 1235.21,
      "std_watts": 88.46,
      "recent_mean_watts": 1379.74,
      "baseline_mean_watts": 1199.08,
      "pct_change": 15.07,
      "trend": "rising"
  }
  ```

### Step 3: Coordinator Prompt Construction (`agents/coordinator.py`)
- The summary dictionary is serialized to a JSON string and injected into the user prompt:
  ```text
  Telemetry summary:
  {
    "n_rows": 200,
    "mean_watts": 1235.21,
    "std_watts": 88.46,
    "recent_mean_watts": 1379.74,
    "baseline_mean_watts": 1199.08,
    "pct_change": 15.07,
    "trend": "rising"
  }
  Choose the next specialist.
  ```

### Step 4: LLM Execution via Google ADK (`call_llm`)
- The prompt is wrapped into a Google GenAI `Content` object.
- The ADK `Runner` executes asynchronously with an `InMemorySessionService`.
- LiteLLM forwards the chat completion request to the local Ollama daemon (`http://localhost:11434/api/chat`) using model `qwen3:4b`.
- The final response event text is gathered and returned as a raw string.

### Step 5: Defensive Parsing and Validation (`parse_routing_response`)
Local reasoning models (e.g., Qwen, DeepSeek) frequently wrap their answers in thought tags (`<think>...</think>`) or markdown code blocks (````json ... ````).
1. `re.sub(r"<think>.*?</think>", "", raw_text, flags=re.DOTALL)` removes internal reasoning traces.
2. Regex removes leading/trailing markdown code fences.
3. Regex `re.search(r"\{.*\}", cleaned, flags=re.DOTALL)` isolates the JSON object.
4. `json.loads()` converts the candidate text into a Python dict.
5. The `next_agent` string is checked against `{"anomaly", "rag", "guardrail", "scheduler", "reporting"}`.
6. If parsing succeeds, returns `(decision_dict, False)`.
7. If any step fails (JSON decode error, missing keys, or unrecognized agent), returns `({"next_agent": "anomaly", "reason": "fallback: unparseable model output"}, True)`.

### Step 6: Audit Trail Recording (`audit.py`)
- The decision, input summary, timestamp (UTC ISO 8601), and `used_fallback` boolean are appended as a single JSON line to `logs/audit.jsonl`.
- Ensures total accountability and transparency.

---

## The Coordinator's JSON Contract

The Coordinator is governed by a strict system prompt instruction:
```text
You are a router agent for the VoltVaidya home energy management system.
You never diagnose problems by yourself.
You receive a telemetry summary and must choose the next specialist agent from exactly:
anomaly, rag, guardrail, scheduler, reporting.
Rule of thumb: if the trend is not stable and no anomaly check has been done yet, choose 'anomaly' first.
You must reply with ONLY a JSON object in this exact format:
{"next_agent": "<one of the five>", "reason": "<one short sentence>"}.
```

### Contract Constraints:
- **Zero Diagnostics**: The Coordinator must never state what is mechanically wrong with the AC (e.g., "compressor failed"). It only selects the diagnostic specialist.
- **Whitelist Strictness**: Only the 5 allowed agent names are valid.
- **Output Purity**: Any conversational preamble (e.g., "Sure, here is the decision:") violates the contract and is caught by the parser.

---

## Why Isolate `call_llm()` in One Function?
In `agents/coordinator.py`, the entire ADK Runner and LiteLLM invocation is isolated into:
```python
def call_llm(prompt: str) -> str:
    ...
```

### Critical Rationale:
1. **Offline Unit Testing**: In `tests/test_coordinator.py`, we use `monkeypatch.setattr(coordinator, "call_llm", lambda _: "...")`. This allows testing all routing, parsing, regex cleaning, and fallback behaviors without requiring Ollama or GPU hardware to run.
2. **Framework Decoupling**: If Google ADK changes its runner API or session signatures in a future version, only `call_llm()` needs updating; `route()`, `main.py`, and the rest of the application remain untouched.
3. **Fault Tolerance Testing**: We can simulate corrupted responses, network timeouts, or invalid agent names simply by mocking `call_llm()` with arbitrary strings.
