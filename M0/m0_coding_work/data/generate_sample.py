"""
Generates synthetic AC power telemetry data for testing and demonstration.
WHAT: Generates 200 rows of 15-minute split-AC wattage readings with upward drift in the last 40 rows.
WHY: Simulates early appliance degradation with reproducible numbers for testing without live sensors.
"""
from datetime import datetime, timedelta
import os
from pathlib import Path
import random
import pandas as pd

DEFAULT_DATA_PATH: str = str(Path(__file__).resolve().parent / "sample_telemetry.csv")


def generate_telemetry_data(n_rows: int = 200, seed: int = 42) -> pd.DataFrame:
    """
    Generate synthetic split-AC power consumption readings.
    WHAT: Produces a DataFrame of timestamps and wattage with gradual degradation drift in recent readings.
    WHY: Provides reproducible input data to test baseline calculation and anomaly detection.
    """
    if not isinstance(n_rows, int) or n_rows < 40:
        raise ValueError("n_rows must be an integer greater than or equal to 40.")

    rng = random.Random(seed)
    start_time = datetime(2026, 9, 1, 0, 0, 0)
    timestamps = [
        (start_time + timedelta(minutes=15 * i)).strftime("%Y-%m-%d %H:%M:%S")
        for i in range(n_rows)
    ]
    
    drift_rows = 40
    baseline_rows = n_rows - drift_rows
    
    # Pre-calculate random noise for all rows in a single batch to improve performance
    noise_values = [rng.uniform(-25.0, 25.0) for _ in range(n_rows)]
    
    watts = []
    
    # First readings: stable baseline around 1200W with minor noise (+/- 25W)
    for i in range(baseline_rows):
        watts.append(round(1200.0 + noise_values[i], 2))
        
    # Last 40 readings: linear upward drift averaging ~15% higher (~180W average increase)
    for i in range(drift_rows):
        drift = (i / float(drift_rows - 1)) * 360.0
        watts.append(round(1200.0 + drift + noise_values[baseline_rows + i], 2))
        
    return pd.DataFrame({"timestamp": timestamps, "watts": watts})


def save_sample_data(output_path: str = DEFAULT_DATA_PATH) -> str:
    """
    Save generated telemetry to a target CSV file.
    WHAT: Ensures destination directory exists and exports the telemetry dataset.
    WHY: Persists test fixture on disk for pipeline runs and test assertions.
    """
    if not output_path or not str(output_path).strip():
        raise ValueError("output_path cannot be empty or None.")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
    df = generate_telemetry_data()
    df.to_csv(output_path, index=False)
    return output_path


if __name__ == "__main__":
    path = save_sample_data()
    print(f"Generated sample telemetry saved to: {path}")
