import os
import requests

HINDSIGHT_BASE = "https://api.hindsight.vectorize.io"
REQUEST_TIMEOUT = 15


def _get_headers() -> dict:
    api_key = os.getenv("HINDSIGHT_API_KEY")
    if not api_key:
        raise RuntimeError("HINDSIGHT_API_KEY is not configured. Add it to your .env file.")
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }


def retain(client_id: str, content: str):
    """Save a memory about a client."""
    payload = {"items": [{"content": content}]}
    response = requests.post(
        f"{HINDSIGHT_BASE}/v1/default/banks/{client_id}/memories",
        json=payload,
        headers=_get_headers(),
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    return response.json()


def recall(client_id: str, query: str):
    """Retrieve relevant memories about a client."""
    payload = {"query": query}
    response = requests.post(
        f"{HINDSIGHT_BASE}/v1/default/banks/{client_id}/memories/recall",
        json=payload,
        headers=_get_headers(),
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    return response.json()
