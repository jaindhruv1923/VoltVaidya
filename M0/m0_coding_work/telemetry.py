"""
Telemetry summary builder for VoltVaidya.
Computes statistical baselines and drift trends from raw power measurements.
"""
from typing import Any

import pandas as pd


def build_summary(csv_path: str) -> dict[str, Any]:
    """
    Build statistical summary of appliance power telemetry from a CSV file.

    Args:
        csv_path (str): The file path to the CSV containing power measurements.

    Returns:
        dict[str, Any]: A dictionary containing statistical metrics such as row count,
        mean, standard deviation, recent and baseline means, percentage change, and trend.

    Raises:
        ValueError: If the CSV file does not contain a 'watts' column.

    WHAT: Computes mean, standard deviation, baseline (first 160 rows), recent window (last 40 rows),
          percentage change, and a categorical trend direction.
    WHY: Reduces raw sensor time series into high-level features for the Coordinator agent to route.
    """
    if not isinstance(csv_path, str) or not csv_path.strip():
        raise ValueError("The csv_path argument must not be empty or None.")

    try:
        with open(csv_path, "r", encoding="utf-8") as f:
            df = pd.read_csv(f, usecols=lambda col: col == "watts")
    except (pd.errors.EmptyDataError, FileNotFoundError) as err:
        raise ValueError(f"Telemetry CSV at {csv_path} must contain a 'watts' column.") from err
    
    if "watts" not in df.columns:
        raise ValueError(f"Telemetry CSV at {csv_path} must contain a 'watts' column.")
    
    n_rows = len(df)
    watts_series = pd.to_numeric(df["watts"], errors="coerce")
    
    mean_watts = round(float(watts_series.mean()), 2)
    std_watts = round(float(watts_series.std()), 2)
    
    # Baseline covers initial steady operation (first 160 readings)
    baseline_slice = watts_series.iloc[:160] if n_rows >= 160 else watts_series
    baseline_mean = round(float(baseline_slice.mean()), 2)
    
    # Recent window monitors degradation (last 40 readings)
    recent_slice = watts_series.iloc[-40:] if n_rows >= 40 else watts_series
    recent_mean = round(float(recent_slice.mean()), 2)
    
    if baseline_mean > 0:
        pct_change = round(((recent_mean - baseline_mean) / baseline_mean) * 100.0, 2)
    else:
        pct_change = 0.0
        
    # Classify trend with +/- 5% boundary threshold
    if pct_change > 5.0:
        trend = "rising"
    elif pct_change < -5.0:
        trend = "falling"
    else:
        trend = "stable"
        
    return {
        "n_rows": n_rows,
        "mean_watts": mean_watts,
        "std_watts": std_watts,
        "recent_mean_watts": recent_mean,
        "baseline_mean_watts": baseline_mean,
        "pct_change": pct_change,
        "trend": trend,
    }
