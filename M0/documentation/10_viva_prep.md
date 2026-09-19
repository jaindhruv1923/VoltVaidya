# 10 - Viva Exam Preparation: Likely Questions & Model Answers

This document prepares you for oral examination questions on Milestone 0. Each answer is grounded directly in the actual implementation code.

---

### Q1: Why did you choose Google ADK rather than LangChain or CrewAI?
**Model Answer**:
"Google ADK (`google-adk`) is a code-first, lightweight framework that provides native session state management (`InMemorySessionService`), an event-driven execution runner (`Runner`), and clean separation of concerns. Unlike heavy frameworks that introduce sprawling abstractions, ADK keeps the codebase small, fast, and transparent—every file in our project is under 120 lines and easy to audit."

---

### Q2: How does Google ADK communicate with a local Ollama model?
**Model Answer**:
"ADK natively uses Google GenAI, but it provides a `LiteLlm` wrapper in `google.adk.models.lite_llm.LiteLlm`. By specifying the model identifier as `'ollama_chat/qwen3:4b'` and passing our local endpoint URL `http://localhost:11434` via the `OLLAMA_API_BASE` environment variable, LiteLLM intercepts ADK chat requests and routes them directly to the local Ollama daemon."

---

### Q3: Why does the Coordinator agent act strictly as a router rather than diagnosing the appliance itself?
**Model Answer**:
"It prevents hallucination and cognitive overload. LLMs excel at qualitative task routing and semantic reasoning, but they make frequent arithmetic mistakes when interpreting time-series sensor data directly. By restricting the Coordinator to evaluating pre-computed summary statistics and selecting specialist agents, we adhere to the principle of single responsibility and preserve determinism."

---

### Q4: What happens if the local LLM outputs invalid JSON or conversational chatter?
**Model Answer**:
"In `agents/coordinator.py`, our `parse_routing_response()` function uses regular expressions to strip out markdown blocks and locate candidate JSON `{...}`. If parsing fails, or if the model hallucinates an unrecognized agent, the function deterministically returns:
`{'next_agent': 'anomaly', 'reason': 'fallback: unparseable model output'}`.
It also sets `used_fallback=True`, immediately recording the event in `logs/audit.jsonl` so the system never crashes."

---

### Q5: Why does the fallback default specifically to the `anomaly` agent?
**Model Answer**:
"Because in a diagnostic energy management system, unexpected or malformed behavior is inherently anomalous. Defaulting to the Anomaly agent ensures that abnormal data is scrutinized safely rather than bypassed or causing a silent system failure."

---

### Q6: How does the parser handle local reasoning models like Qwen or DeepSeek that generate `<think>` blocks?
**Model Answer**:
"Many modern local models output their internal chain-of-thought wrapped in `<think>...</think>` tags before their final answer. In `parse_routing_response()`, we explicitly run `re.sub(r'<think>.*?</think>', '', raw_text, flags=re.DOTALL)`. This removes the entire thought block before attempting JSON extraction, preventing parse errors."

---

### Q7: Why did you isolate `call_llm()` into its own function?
**Model Answer**:
"To decouple model inference from routing logic. This isolation allows unit tests in `tests/test_coordinator.py` to use `monkeypatch` to substitute `call_llm` with mock string responses. As a result, our entire test suite runs offline in less than one second without requiring Ollama or GPU hardware."

---

### Q8: How does `telemetry.py` compute power drift? Why split 200 readings into 160 and 40?
**Model Answer**:
"The 200 readings represent 15-minute intervals across approximately two days of split-AC operation. The first 160 readings (80% of the dataset) represent normal, steady-state baseline consumption (~1200 W). The final 40 readings (20%) represent the recent observation window. By calculating `((recent_mean - baseline_mean) / baseline_mean) * 100`, we detect gradual mechanical drift (+15.07%) before catastrophic failure occurs."

---

### Q9: Why did you choose JSONL for the audit log rather than a database like SQLite?
**Model Answer**:
"JSONL (JSON Lines) is append-only. Each log entry is written as an atomic, newline-delimited record. If an application crashes mid-run, existing records remain completely uncorrupted. Furthermore, JSONL files are human-readable, simple to stream, and easily ingested by log analytics tools without needing database schema migrations."

---

### Q10: How does VoltVaidya protect household privacy?
**Model Answer**:
"Electrical wattage data reveals intimate details of domestic life—such as cooking, occupancy, and sleep patterns. VoltVaidya runs entirely on-device using a local Ollama instance (`qwen3:4b`). No energy data, statistical metrics, or diagnostic prompts ever leave the household network."

---

### Q11: How would you add a new specialist agent (e.g. Milestone 2 Anomaly Agent)?
**Model Answer**:
"Three simple steps:
1. Implement the real detection algorithm inside `agents/anomaly_agent.py` replacing the stub `run(payload)` function.
2. Ensure the agent name is included in `coordinator.ALLOWED_AGENTS`.
3. Update the coordinator's prompt description so it knows the input prerequisites and output capabilities of the new agent."

---

### Q12: Why did you need `pytest.ini` with `pythonpath = .`?
**Model Answer**:
"We chose a clean, flat layout where modules like `telemetry.py`, `audit.py`, and `config.py` live directly inside the source folder. When running `pytest` from the command line, Python does not automatically include the current working directory in `sys.path`. Adding `pythonpath = .` in `pytest.ini` ensures pytest reliably resolves all local imports without modifying application source code."
