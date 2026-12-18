"""
Main entry point for VoltVaidya.
Loads telemetry data, builds statistical summary, routes to specialist, and records audit trail.
"""
import os
from pathlib import Path
import sys
from audit import log_decision
from config import OLLAMA_API_BASE, OLLAMA_MODEL
from telemetry import build_summary
from agents import coordinator

DEFAULT_CSV_PATH = str(Path(__file__).resolve().parent / "data" / "sample_telemetry.csv")
CONNECTION_ERR_KEYWORDS = ("connect", "refused", "connection", "11434")


def run_pipeline(csv_path: str = DEFAULT_CSV_PATH) -> None:
    """
    Run the end-to-end M0 pipeline from telemetry ingestion to specialist routing.
    WHAT: Ingests CSV data, computes summary, queries coordinator, logs decision, and displays output.
    WHY: Demonstrates the foundational telemetry-to-agent coordination workflow.
    """
    if not csv_path:
        raise ValueError("Telemetry file path cannot be empty or None.")

    if not os.path.exists(csv_path):
        print(f"Telemetry file not found at {csv_path}. Generating sample data...")
        from data.generate_sample import save_sample_data
        save_sample_data(csv_path)

    print("=== VoltVaidya (Electricity Doctor) ===")
    print(f"Reading telemetry from: {csv_path}")
    summary = build_summary(csv_path)

    print("\n--- Telemetry Summary ---")
    print(f"Total Readings     : {summary['n_rows']}")
    print(f"Overall Mean       : {summary['mean_watts']} W (std: {summary['std_watts']} W)")
    print(f"Baseline (first 160): {summary['baseline_mean_watts']} W")
    print(f"Recent (last 40)   : {summary['recent_mean_watts']} W")
    print(f"Percentage Change  : {summary['pct_change']}%")
    print(f"Calculated Trend   : {summary['trend'].upper()}")

    print("\nConsulting Coordinator Agent...")
    try:
        decision = coordinator.route(summary)
    except Exception as exc:
        err_msg_lower = str(exc).lower()
        if any(keyword in err_msg_lower for keyword in CONNECTION_ERR_KEYWORDS):
            print("\n[ERROR] Could not connect to Ollama.")
            print(f"Please make sure Ollama is running at {OLLAMA_API_BASE} and '{OLLAMA_MODEL}' is pulled.")
            print("To start Ollama, open a terminal and run: ollama serve")
            sys.exit(1)
        raise

    if not isinstance(decision, dict) or "next_agent" not in decision or "reason" not in decision:
        raise ValueError("Coordinator returned invalid or incomplete decision structure.")

    # Record decision if route did not already log it as fallback
    is_fallback = "fallback" in decision.get("reason", "").lower()
    if not is_fallback:
        log_decision(summary, decision["next_agent"], decision["reason"], used_fallback=False)

    print("\n--- Coordinator Routing Decision ---")
    print(f"Next Specialist Agent : {decision['next_agent']}")
    print(f"Routing Rationale     : {decision['reason']}")
    print(f"Decision logged to    : logs/audit.jsonl")


if __name__ == "__main__":
    run_pipeline()
