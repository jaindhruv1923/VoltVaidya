"""
Unit tests for telemetry summary calculations.
Tests baseline windowing, percentage drift calculations, and trend classification.
"""
import os
import pytest
from telemetry import build_summary
from data.generate_sample import save_sample_data


@pytest.fixture(scope="module")
def sample_csv(tmp_path_factory):
    """
    Generate reproducible sample telemetry CSV for summary testing.
    WHAT: Creates a temporary sample CSV file using generate_sample.
    WHY: Ensures test reproducibility without relying on static files in the workspace.
    """
    tmp_dir = tmp_path_factory.mktemp("telemetry_data")
    csv_file = str(tmp_dir / "test_sample.csv")
    save_sample_data(csv_file)
    return csv_file


def test_build_summary_trend_and_pct_change(sample_csv):
    """
    Verify that build_summary correctly flags rising consumption within expected bounds.
    WHAT: Asserts that trend is 'rising' and percentage change is between 10% and 20%.
    WHY: Verifies the statistical drift calculation matches synthetic degradation profile.
    """
    summary = build_summary(sample_csv)
    
    assert summary["n_rows"] == 200
    assert summary["trend"] == "rising"
    assert 10.0 <= summary["pct_change"] <= 20.0
    assert summary["recent_mean_watts"] > summary["baseline_mean_watts"]
    assert "mean_watts" in summary
    assert "std_watts" in summary


def test_build_summary_single_row_and_empty_csv(tmp_path):
    """Verify single-row CSV avoids NaN std and empty CSV raises ValueError."""
    single_csv = tmp_path / "single.csv"
    single_csv.write_text("timestamp,watts\n2026-09-01 00:00:00,1210.5\n", encoding="utf-8")
    summary = build_summary(str(single_csv))
    assert summary["n_rows"] == 1
    assert summary["std_watts"] == 0.0
    assert summary["trend"] == "stable"

    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("timestamp,watts\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no valid 'watts' readings"):
        build_summary(str(empty_csv))


def test_generate_sample_small_n_rows_and_relative_path(tmp_path, monkeypatch):
    """Verify small n_rows (<40) and relative filenames work without crashing."""
    from data.generate_sample import generate_telemetry_data

    df_small = generate_telemetry_data(n_rows=10, seed=7)
    assert len(df_small) == 10

    monkeypatch.chdir(tmp_path)
    out = save_sample_data("relative_sample.csv")
    assert out == "relative_sample.csv"
    assert (tmp_path / "relative_sample.csv").is_file()
