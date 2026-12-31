"""
RAG diagnostic agent stub for VoltVaidya.
Placeholder module for appliance manual retrieval and grounded explanation.
"""

from typing import Dict, Any

AGENT_RESPONSE: Dict[str, Any] = {"agent": "rag", "status": "stub", "note": "not implemented yet"}

def run(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Execute RAG diagnostic stub.

    Acts as an interface boundary until the Milestone 2 RAG retriever
    is implemented.

    Args:
        payload: Input dictionary containing diagnostic query or request data.

    Returns:
        dict: A status dictionary containing agent name, status, and note.
    """
    if payload is None:
        raise ValueError("payload cannot be None")
    if not isinstance(payload, dict):
        raise TypeError("payload must be a dictionary")
    return AGENT_RESPONSE
