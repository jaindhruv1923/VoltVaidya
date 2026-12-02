"""
Coordinator agent for VoltVaidya.
Routes telemetry summaries to the appropriate specialist agent using Google ADK and LiteLlm.
"""
import json
import re
from audit import log_decision
from config import OLLAMA_MODEL

ALLOWED_AGENTS = {"anomaly", "rag", "guardrail", "scheduler", "reporting"}
COORDINATOR_INSTRUCTION = (
    "You are a router agent for the VoltVaidya home energy management system. "
    "You never diagnose problems by yourself. "
    "You receive a telemetry summary and must choose the next specialist agent from exactly: "
    "anomaly, rag, guardrail, scheduler, reporting. "
    "Rule of thumb: if the trend is not stable and no anomaly check has been done yet, choose 'anomaly' first. "
    "You must reply with ONLY a JSON object in this exact format: "
    '{"next_agent": "<one of the five>", "reason": "<one short sentence>"}.'
)


def get_coordinator_agent():
    """
    Construct the ADK LlmAgent configured with LiteLlm and Ollama.
    WHAT: Builds the LlmAgent instance with coordinator system prompt and model settings.
    WHY: Encapsulates agent configuration so it can be re-instantiated or configured lazily.
    """
    from google.adk.agents import LlmAgent
    from google.adk.models.lite_llm import LiteLlm
    return LlmAgent(
        name="coordinator",
        model=LiteLlm(model=f"ollama_chat/{OLLAMA_MODEL}"),
        instruction=COORDINATOR_INSTRUCTION,
    )


def call_llm(prompt: str) -> str:
    """
    Invoke the coordinator agent with the given prompt string using ADK Runner.
    WHAT: Runs prompt through ADK Runner with InMemorySessionService and collects final text.
    WHY: Isolates the external LLM call in one place so unit tests can mock it easily.
    """
    import asyncio
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import types

    agent = get_coordinator_agent()
    session_service = InMemorySessionService()
    runner = Runner(agent=agent, app_name="voltvaidya", session_service=session_service)
    msg = types.Content(role="user", parts=[types.Part.from_text(text=prompt)])

    async def _execute():
        # First ensure session exists
        await session_service.create_session(app_name="voltvaidya", user_id="user_1", session_id="session_1")
        response_text = ""
        async for event in runner.run_async(user_id="user_1", session_id="session_1", new_message=msg):
            if hasattr(event, "is_final_response") and event.is_final_response():
                if event.content and event.content.parts:
                    response_text = event.content.parts[0].text
        return response_text

    return asyncio.run(_execute())


def _extract_routing_dict(cleaned_text: str) -> dict | None:
    """Scan cleaned model output for the first valid JSON object mapping."""
    decoder = json.JSONDecoder()
    for idx, ch in enumerate(cleaned_text):
        if ch != "{":
            continue
        try:
            parsed, _ = decoder.raw_decode(cleaned_text, idx)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed
    return None


def parse_routing_response(raw_text: str) -> tuple[dict, bool]:
    """
    Extract and validate routing JSON from model response text.
    WHAT: Cleans <think> tags, strips markdown fences, and parses JSON keys.
    WHY: Local models often output reasoning tags or markdown blocks that break raw json.loads.
    """
    fallback = {"next_agent": "anomaly", "reason": "fallback: unparseable model output"}
    if not isinstance(raw_text, str):
        return fallback, True

    cleaned = re.sub(r"<think>.*?</think>", "", raw_text, flags=re.DOTALL).strip()
    if "```" in cleaned:
        cleaned = re.sub(r"^```(?:json)?", "", cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r"```$", "", cleaned, flags=re.MULTILINE).strip()

    data = _extract_routing_dict(cleaned)
    if isinstance(data, dict):
        raw_agent = data.get("next_agent")
        raw_reason = data.get("reason")
        if isinstance(raw_agent, str) and isinstance(raw_reason, str):
            agent = raw_agent.strip().lower()
            reason = raw_reason.strip()
            if agent in ALLOWED_AGENTS and reason:
                return {"next_agent": agent, "reason": reason}, False

    return fallback, True


def route(summary: dict) -> dict:
    """
    Route telemetry summary to the next specialist agent.
    WHAT: Queries LLM via call_llm, validates the target agent, logs fallbacks, and returns decision.
    WHY: Serves as the public interface for the Coordinator milestone.
    """
    prompt = f"Telemetry summary:\n{json.dumps(summary, indent=2)}\nChoose the next specialist."
    raw_response = call_llm(prompt)
    decision, used_fallback = parse_routing_response(raw_response)
    if used_fallback:
        log_decision(summary, decision["next_agent"], decision["reason"], used_fallback=True)
    return decision
