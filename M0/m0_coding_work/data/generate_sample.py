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

    random.seed(seed)
    start_time = datetime(2026, 9, 1, 0, 0, 0)
    timestamps = [start_time + timedelta(minutes=15 * i) for i in range(n_rows)]
    
    baseline_rows = n_rows - 40
    watts = []
    
    # First 160 readings: stable baseline around 1200W with minor noise (+/- 25W)
    for _ in range(baseline_rows):
        noise = random.uniform(-25.0, 25.0)
        watts.append(round(1200.0 + noise, 2))
        
    # Last 40 readings: linear upward drift averaging ~15% higher (~180W average increase)
    for i in range(40):
        noise = random.uniform(-25.0, 25.0)
        drift = (i / 39.0) * 360.0
        watts.append(round(1200.0 + drift + noise, 2))
        
    return pd.DataFrame({"timestamp": [ts.strftime("%Y-%m-%d %H:%M:%S") for ts in timestamps], "watts": watts})


def save_sample_data(output_path: str = DEFAULT_DATA_PATH) -> str:
    """
    Save generated telemetry to a target CSV file.
    WHAT: Ensures destination directory exists and exports the telemetry dataset.
    WHY: Persists test fixture on disk for pipeline runs and test assertions.
    """
    if not output_path:
        raise ValueError("output_path cannot be empty or None.")

    dirname = os.path.dirname(output_path)
    if dirname:
        os.makedirs(dirname, exist_ok=True)
        
    df = generate_telemetry_data()
    df.to_csv(output_path, index=False)
    return output_path


if __name__ == "__main__":
    path = save_sample_data()
    print(f"Generated sample telemetry saved to: {path}")
