import os
from groq import Groq
from memory import retain, recall


def _get_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured. Add it to your .env file.")
    return Groq(api_key=api_key)


def _safe_recall(client_id: str, query: str) -> str:
    try:
        memories = recall(client_id, query)
        return "\n".join([m.get("content", "") for m in memories.get("results", []) if m.get("content")])
    except Exception:
        return ""


def get_opening_brief(client_id: str, client_name: str, project: str) -> str:
    """Generate a memory-powered brief before the conversation starts."""
    memory_text = _safe_recall(client_id, f"summary of all work and preferences for {client_name}")

    system_prompt = f"""You are a smart assistant helping a freelancer manage their client relationships.
You have access to the complete history of interactions with this client.

Client: {client_name}
Project: {project}

Here is everything you remember about this client:
{memory_text or "No prior memories found yet."}

Generate a short, warm briefing (3-4 sentences) for the freelancer before they start this session.
Mention: what was last discussed, any pending items, and one preference to keep in mind.
Speak directly to the freelancer. Start with "Welcome back."
Do not make up details. Only use what's in the memory above."""

    try:
        client = _get_client()
        response = client.chat.completions.create(
            model="qwen/qwen3-32b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "Give me the client brief."},
            ],
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception:
        if memory_text:
            return f"Welcome back. Here's what I remember about {client_name}: {memory_text[:300]}..."
        return f"Welcome back. Ready to work on {project} with {client_name}."


def chat_with_client(
    client_id: str,
    client_name: str,
    project: str,
    conversation_history: list,
    user_message: str,
) -> str:
    """Handle a conversation turn, with memory context injected."""
    memory_text = _safe_recall(client_id, user_message)

    system_prompt = f"""You are helping a freelancer communicate with their client {client_name}
about the project: {project}.

Relevant memories about this client:
{memory_text or "No stored memories matched this query."}

Use this context naturally in your response.
Be professional, concise, and reference past interactions when relevant."""

    messages = [{"role": "system", "content": system_prompt}] + conversation_history
    messages.append({"role": "user", "content": user_message})

    try:
        client = _get_client()
        response = client.chat.completions.create(
            model="qwen/qwen3-32b",
            messages=messages,
            temperature=0.7,
        )
        assistant_reply = response.choices[0].message.content
    except Exception as e:
        assistant_reply = f"I encountered an issue: {str(e)}. Please try again."

    try:
        retain(client_id, f"Freelancer said: {user_message}. Agent responded: {assistant_reply[:200]}")
    except Exception:
        pass

    return assistant_reply
