import json
from app.llm import ask_llm
from app import memory


INTENT_PROMPT = """The user is following a procedure. Classify their message.

Current step: {step_text}

Message: {message}

Classify as ONE of:
- "advance": user confirms done and wants the next step (e.g., "done", "ok", "next")
- "step_help": user asks a question about the CURRENT step
- "topic_change": user asks about something unrelated

Return ONLY JSON:
{{"intent": "<advance|step_help|topic_change>"}}
"""


def _parse_intent(reply: str) -> str:
    """Extract intent from LLM reply. Defaults to 'step_help' on failure."""
    try:
        start = reply.find("{")
        end = reply.rfind("}")
        if start == -1 or end == -1:
            return "step_help"
        data = json.loads(reply[start:end + 1])
        intent = data.get("intent", "step_help")
        if intent not in {"advance", "step_help", "topic_change"}:
            return "step_help"
        return intent
    except Exception:
        return "step_help"


def handle_in_procedure(message: str) -> dict:
    """Handle a user message while mid-procedure."""

    step_text = memory.current_step_text() or ""

    # 1. Classify the message
    reply = ask_llm(
        system_prompt="You are a classifier. Return JSON only.",
        user_prompt=INTENT_PROMPT.format(step_text=step_text, message=message),
    )
    intent = _parse_intent(reply)

    # 2. Route based on intent
    if intent == "advance":
        advanced = memory.advance()
        if not advanced:
            return {
                "answer": "Procedure complete. What's next?",
                "sources": [],
            }
        state = memory.get_state()
        return {
            "answer": f"Step {state['current_step'] + 1}:\n\n{memory.current_step_text()}",
            "sources": [],
        }

    if intent == "step_help":
        prompt = f"""The user is on this step of a procedure:

{step_text}

They asked: {message}

Answer using only that step's information. Be concise.
"""
        answer = ask_llm("You are a helpful assistant.", prompt)
        return {"answer": answer, "sources": []}

    # topic_change
    memory.reset()
    return {
        "answer": "Okay, we've ended the procedure. Ask me anything.",
        "sources": [],
    }