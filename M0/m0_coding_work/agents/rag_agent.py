"""
RAG diagnostic agent stub for VoltVaidya.
Placeholder module for appliance manual retrieval and grounded explanation.
"""

AGENT_RESPONSE = {"agent": "rag", "status": "stub", "note": "not implemented yet"}


def run(payload: dict) -> dict:
    """Execute RAG diagnostic stub.

    Acts as an interface boundary until the Milestone 2 RAG retriever
    is implemented.

    Args:
        payload: Input dictionary containing diagnostic query or request data.

    Returns:
        dict: A status dictionary containing agent name, status, and note.
    """
    return AGENT_RESPONSE
