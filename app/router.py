import json
from app.llm import ask_llm


# ============================================================
# THE PROMPT — what the LLM sees when classifying
# ============================================================
ROUTER_PROMPT = """You are a query classifier for a manufacturing knowledge assistant.

Classify the user's query into EXACTLY ONE of these categories:

- conversation: greetings, thanks, small talk, or questions about the assistant itself.
  Examples:
    "hi"
    "hello"
    "thanks"
    "who are you?"
    "what can you do?"
    "good morning"

- resources: user asks what TOOLS, PARTS, or SPECS are needed for a procedure.
  Examples:
    "what tools do I need for the CNC tool change?"
    "what parts are used in the press calibration?"

- procedures: user asks WHICH procedures exist for a machine or tool.
  Examples:
    "what procedures are on Press-03?"
    "which procedures use the torque_wrench?"

- next_step: user asks about the NEXT step or what comes after a specific step.
  Examples:
    "what's the next step?"
    "what comes after step 2?"

- semantic: everything else — general questions about manufacturing procedures.
  Examples:
    "what torque does the hydraulic hose need?"
    "how do I change a tool holder?"

Return ONLY valid JSON, no other text:
{"intent": "<conversation|resources|procedures|next_step|semantic>", "confidence": 0.0}
"""
# ============================================================
# LAYER 1 — RULES (fast path for obvious cases)
# ============================================================
def classify_with_rules(query: str) -> dict | None:
    """
    Match obvious patterns by keyword.
    Returns {"intent": ..., "confidence": 1.0} if matched, else None.
    """
    q = query.lower().strip()

    # --- resources ---
    resource_phrases = [
        "what tools", "what parts", "what specs",
        "all tools", "all parts", "all specs",
        "list tools", "list parts", "list specs",
    ]
    if any(p in q for p in resource_phrases):
        return {"intent": "resources", "confidence": 1.0}

    # --- procedures ---
    procedure_phrases = [
        "what procedures", "which procedures",
        "procedures on", "procedures use",
        "procedures does", "procedures are",
        "list procedures",
    ]
    if any(p in q for p in procedure_phrases):
        return {"intent": "procedures", "confidence": 1.0}

    # --- next_step ---
    next_phrases = ["next step", "what comes after", "after step"]
    if any(p in q for p in next_phrases):
        return {"intent": "next_step", "confidence": 1.0}

    return None


# ============================================================
# LAYER 2 — LLM (flexible classification)
# ============================================================
def classify_with_llm(query: str) -> dict:
    """
    Ask the LLM to classify the query.
    Returns {"intent": ..., "confidence": ...} always.
    On any failure, defaults to {"intent": "semantic", "confidence": 0.0}.
    """
    reply = ask_llm(
        system_prompt=ROUTER_PROMPT,
        user_prompt=f"Query: {query}",
    )

    # Find the JSON object in the reply (in case the LLM wrapped it)
    try:
        start = reply.find("{")
        end = reply.rfind("}")
        if start == -1 or end == -1:
            raise ValueError("No JSON object in reply")
        data = json.loads(reply[start:end + 1])
    except (ValueError, json.JSONDecodeError):
        return {"intent": "semantic", "confidence": 0.0}

    # Validate the intent
    intent = data.get("intent", "semantic")
    if intent not in {"conversation", "resources", "procedures", "next_step", "semantic"}:
        return {"intent": "semantic", "confidence": 0.0}

    return {
        "intent": intent,
        "confidence": float(data.get("confidence", 0.0)),
    }


# ============================================================
# LAYER 3 — CACHE (module-level dict)
# ============================================================
_classification_cache: dict = {}


# ============================================================
# THE PUBLIC FUNCTION — the router
# ============================================================
def classify(query: str) -> dict:
    """
    Classify a query. Order of attempts:
      1. Cache (instant)
      2. Rules (instant)
      3. LLM (slow but flexible)

    Always returns {"intent": ..., "confidence": ...}.
    """
    key = query.strip().lower()

    # 1. Cache hit
    if key in _classification_cache:
        return _classification_cache[key]

    # 2. Rules
    rule_result = classify_with_rules(query)
    if rule_result:
        _classification_cache[key] = rule_result
        return rule_result

    # 3. LLM
    llm_result = classify_with_llm(query)
    _classification_cache[key] = llm_result
    return llm_result