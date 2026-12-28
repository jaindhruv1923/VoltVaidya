"""
Unit tests for telemetry summary calculations.
Tests baseline windowing, percentage drift calculations, and trend classification.
"""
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
    sample_file = tmp_path_factory.mktemp("telemetry_data") / "test_sample.csv"
    csv_path = str(sample_file)
    save_sample_data(csv_path)
    return csv_path


def test_build_summary_trend_and_pct_change(sample_csv):
    """
    Verify that build_summary correctly flags rising consumption within expected bounds.
    WHAT: Asserts that trend is 'rising' and percentage change is between 10% and 20%.
    WHY: Verifies the statistical drift calculation matches synthetic degradation profile.
    """
    summary = build_summary(sample_csv)
    
    assert isinstance(summary, dict), "build_summary must return a dictionary"
    assert summary["n_rows"] == 200
    assert summary["trend"] == "rising"
    assert 10.0 <= summary["pct_change"] <= 20.0
    assert summary["recent_mean_watts"] > summary["baseline_mean_watts"]
    assert "mean_watts" in summary
    assert "std_watts" in summary


def test_build_summary_nonexistent_file():
    """
    Verify that build_summary raises appropriate error for non-existent file path.
    WHAT: Asserts Exception (FileNotFoundError or ValueError) is raised for invalid path.
    WHY: Ensures telemetry processing fails safely on missing input files.
    """
    with pytest.raises((FileNotFoundError, ValueError, TypeError)):
        build_summary("non_existent_file.csv")
