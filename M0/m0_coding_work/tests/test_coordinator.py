"""
Unit tests for Coordinator routing logic.
Tests JSON parsing, think/markdown cleaning, and fallback mechanisms with a mocked LLM call.
"""
import pytest
from agents import coordinator

@pytest.fixture(autouse=True)
def mock_coordinator_audit(monkeypatch):
    """
    Mock audit log_decision during coordinator tests.
    WHAT: Intercepts audit logging calls from route().
    WHY: Prevents test runs from polluting the production audit log file.
    """
    monkeypatch.setattr(coordinator, "log_decision", lambda *args, **kwargs: None)

DUMMY_SUMMARY = {
    "n_rows": 200,
    "mean_watts": 1245.0,
    "std_watts": 62.0,
    "recent_mean_watts": 1380.0,
    "baseline_mean_watts": 1200.0,
    "pct_change": 15.0,
    "trend": "rising",
}


def test_valid_json_routing(monkeypatch):
    """
    Verify that a clean JSON response from LLM is correctly parsed and routed.
    WHAT: Returns standard JSON string from mocked call_llm and asserts target specialist.
    WHY: Validates expected happy path for LLM routing.
    """
    expected = '{"next_agent": "anomaly", "reason": "Drift detected in consumption."}'
    monkeypatch.setattr(coordinator, "call_llm", lambda _: expected)

    decision = coordinator.route(DUMMY_SUMMARY)
    assert decision["next_agent"] == "anomaly"
    assert decision["reason"] == "Drift detected in consumption."


def test_markdown_and_think_tag_cleaning(monkeypatch):
    """
    Verify that think blocks and markdown code fences are stripped before parsing.
    WHAT: Provides response wrapped with <think> reasoning tags and ```json blocks.
    WHY: Handles raw output quirks typical of local reasoning models (e.g. Qwen/DeepSeek).
    """
    wrapped = (
        "<think>Data indicates a 15% increase, so anomaly check is needed.</think>\n"
        "```json\n"
        '{"next_agent": "anomaly", "reason": "Upward trend requires anomaly model."}\n'
        "```"
    )
    monkeypatch.setattr(coordinator, "call_llm", lambda _: wrapped)

    decision = coordinator.route(DUMMY_SUMMARY)
    assert decision["next_agent"] == "anomaly"
    assert decision["reason"] == "Upward trend requires anomaly model."


def test_garbage_reply_triggers_fallback(monkeypatch):
    """
    Verify that unparseable non-JSON text safely triggers the fallback route.
    WHAT: Provides unstructured conversational text and checks for fallback payload.
    WHY: Prevents system crashes if local LLM fails to output JSON.
    """
    monkeypatch.setattr(coordinator, "call_llm", lambda _: "I cannot parse this telemetry data properly.")

    decision = coordinator.route(DUMMY_SUMMARY)
    assert decision["next_agent"] == "anomaly"
    assert decision["reason"] == "fallback: unparseable model output"


def test_unknown_agent_triggers_fallback(monkeypatch):
    """
    Verify that an invalid or hallucinated agent name triggers the fallback route.
    WHAT: Feeds valid JSON naming an unrecognized agent name and verifies fallback.
    WHY: Enforces strict whitelist validation on routing destinations.
    """
    invalid = '{"next_agent": "hallucinated_agent", "reason": "Need outside help."}'
    monkeypatch.setattr(coordinator, "call_llm", lambda _: invalid)

    decision = coordinator.route(DUMMY_SUMMARY)
    assert decision["next_agent"] == "anomaly"
    assert decision["reason"] == "fallback: unparseable model output"


def test_non_string_payload_and_field_types_trigger_fallback(monkeypatch):
    """Non-string raw replies and non-string JSON field types safely fall back."""
    monkeypatch.setattr(coordinator, "call_llm", lambda _: None)
    assert coordinator.route(DUMMY_SUMMARY)["reason"] == "fallback: unparseable model output"

    monkeypatch.setattr(coordinator, "call_llm", lambda _: '{"next_agent": 42, "reason": null}')
    assert coordinator.route(DUMMY_SUMMARY)["reason"] == "fallback: unparseable model output"


def test_prose_braces_around_json_still_parse(monkeypatch):
    """Surrounding braces in reasoning notes must not break JSON object extraction."""
    response = (
        "Note {context: rising trend} -> "
        '{"next_agent": "reporting", "reason": "Generate summary report."} '
        "{end}"
    )
    monkeypatch.setattr(coordinator, "call_llm", lambda _: response)

    decision = coordinator.route(DUMMY_SUMMARY)
    assert decision["next_agent"] == "reporting"
    assert decision["reason"] == "Generate summary report."
