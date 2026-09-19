# 05 - How to Setup and Run (Windows)

This document provides complete, step-by-step instructions for running VoltVaidya M0 on Windows.

---

## 1. Prerequisites

1. **Python 3.10+**: Ensure Python is installed and added to your Windows PATH. (This project was verified with Python 3.14.7).
2. **Ollama**:
   - Download and install Ollama from [ollama.com](https://ollama.com).
   - Pull the required model in a PowerShell terminal:
     ```powershell
     ollama pull qwen3:4b
     ```
   - Verify Ollama is running at `http://localhost:11434` (Ollama runs as a background service on Windows by default, or run `ollama serve`).

---

## 2. Environment Setup

### Workspace Architecture Note:
The shared virtual environment `.venv` resides at the **root of the workspace** (`VoltVaidya/.venv`), while the source code resides in `VoltVaidya/M0/m0_coding_work/`.

### Step A: Open PowerShell at Project Root
```powershell
cd c:\Users\jaind\Desktop\Projects\VoltVaidya
```

### Step B: Create Virtual Environment (If not already created)
```powershell
python -m venv .venv
```

### Step C: Activate Virtual Environment
```powershell
.venv\Scripts\Activate.ps1
```
*(If using standard Command Prompt `cmd.exe`, run: `.venv\Scripts\activate.bat`)*

> [!TIP]
> **PowerShell Execution Policy Error**:
> If Windows blocks script execution with `cannot be loaded because running scripts is disabled on this system`, run this command in PowerShell:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

### Step D: Install Dependencies
```powershell
.venv\Scripts\pip install -r M0\m0_coding_work\requirements.txt
```

---

## 3. Running Automated Tests

All 6 automated tests run **100% offline** without needing Ollama or internet access:

Navigate into the coding directory:
```powershell
cd c:\Users\jaind\Desktop\Projects\VoltVaidya\M0\m0_coding_work
..\..\.venv\Scripts\pytest -v
```
Or with activated venv:
```powershell
pytest -v
```

**Expected Output**:
```text
tests/test_audit_log.py::test_log_decision_writes_valid_jsonl PASSED     [ 16%]
tests/test_coordinator.py::test_valid_json_routing PASSED                [ 33%]
tests/test_coordinator.py::test_markdown_and_think_tag_cleaning PASSED   [ 50%]
tests/test_coordinator.py::test_garbage_reply_triggers_fallback PASSED   [ 66%]
tests/test_coordinator.py::test_unknown_agent_triggers_fallback PASSED   [ 83%]
tests/test_summary.py::test_build_summary_trend_and_pct_change PASSED    [100%]
============================== 6 passed ==============================
```

---

## 4. Running the Main Pipeline

Ensure Ollama is running locally, then execute:

```powershell
cd c:\Users\jaind\Desktop\Projects\VoltVaidya\M0\m0_coding_work
..\..\.venv\Scripts\python main.py
```
Or with activated venv:
```powershell
python main.py
```

**Expected Output**:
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

---

## 5. Common Errors and Troubleshooting

### 1. `[ERROR] Could not connect to Ollama.`
- **Cause**: Ollama is not running or blocked by a local firewall.
- **Fix**: Open a new terminal and run:
  ```powershell
  ollama serve
  ```
  Test in your browser: open `http://localhost:11434` and verify it displays `Ollama is running`.

### 2. `model "qwen3:4b" not found`
- **Cause**: The model weights have not been downloaded yet.
- **Fix**: In your terminal, pull the model:
  ```powershell
  ollama pull qwen3:4b
  ```

### 3. `ModuleNotFoundError: No module named 'telemetry'` (or `audit`, `agents`)
- **Cause**: Pytest or Python was executed outside `M0/m0_coding_work` without `pytest.ini`.
- **Fix**: Run commands from inside `M0/m0_coding_work/` where `pytest.ini` defines `pythonpath = .`.

### 4. `UnicodeDecodeError` on Windows
- **Cause**: Windows default code page encountering special characters.
- **Fix**: Set Python to enforce UTF-8 in your terminal session:
  ```powershell
  $env:PYTHONUTF8=1
  ```
