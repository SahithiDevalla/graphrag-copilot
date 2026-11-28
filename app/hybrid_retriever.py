import re
from app.semantic_search import semantic_search
from app.graph_search import (
    steps_of_procedure,
    procedures_of_machine,
    procedures_using_tool,
    resources_for_procedure,
)
from app.router import classify


# -----------------------------------------------------------
# 1. EXTRACT ENTITY NAME FROM QUERY
# -----------------------------------------------------------
def extract_machine(query: str) -> str | None:
    # Explicit ID first
    match = re.search(r"(CNC-\d+|Press-\d+)", query, re.IGNORECASE)
    if match:
        return match.group(1)

    # Fall back to generic words
    q = query.lower()
    if "cnc" in q:
        return "CNC-01"
    if "press" in q:
        return "Press-03"

    return None


def extract_tool(query: str) -> str | None:
    tools = ["torque_wrench", "hex_key", "lockout_kit", "dial_indicator",
             "wrench", "cloth", "drain_pan", "funnel"]
    for t in tools:
        if t in query.lower():
            return t
    return None


# -----------------------------------------------------------
# 2. HYBRID RETRIEVE
# -----------------------------------------------------------
def hybrid_retrieve(query: str, top_k: int = 5, min_score: float = 0.50):
    result = classify(query)
    query_type = result["intent"]

    # -------- PROCEDURES: which procedures exist for a machine/tool --------
    if query_type == "procedures":
        machine = extract_machine(query)
        tool = extract_tool(query)
        if machine:
            rows = procedures_of_machine(machine)
            return [{
                "type": "procedure_list",
                "source": "machine",
                "key": machine,
                "procedures": [r["procedure"] for r in rows],
            }]
        if tool:
            rows = procedures_using_tool(tool)
            return [{
                "type": "procedure_list",
                "source": "tool",
                "key": tool,
                "procedures": [r["procedure"] for r in rows],
            }]

    # -------- RESOURCES: what tools/parts/specs for procedure X --------
    if query_type == "resources":
        # Extract machine if mentioned — we'll use it to filter
        machine = extract_machine(query)

        # Vector search retrieves candidates
        steps = semantic_search(query, top_k=top_k, min_score=min_score)

        # If a machine was mentioned, keep only steps from procedures on it
        if machine:
            procs_on_machine = {
                r["procedure"] for r in procedures_of_machine(machine)
            }
            steps = [s for s in steps if s["procedure"] in procs_on_machine]

        if not steps:
            return []

        # Trust the reranker: pick the top step's procedure
        primary = steps[0]["procedure"]
        rows = resources_for_procedure(primary)
        r = rows[0]
        return [{
            "type": "resource",
            "procedure": primary,
            "tools": r["tools"],
            "parts": r["parts"],
            "specs": r["specs"],
        }]

    # -------- NEXT STEP: not yet handled (Session 9 will add memory) --------
    if query_type == "next_step":
        return []

    # -------- DEFAULT: semantic (vector search + graph expand) --------
    steps = semantic_search(query, top_k=top_k, min_score=min_score)
    if not steps:
        return []

    primary_procedure = steps[0]["procedure"]
    all_steps = steps_of_procedure(primary_procedure)

    return [{
        "type": "procedure_steps",
        "procedure": primary_procedure,
        "steps": all_steps,
        "vector_hits": steps,
    }]