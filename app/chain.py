# -----------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------
from app import memory
from app.procedure_flow import handle_in_procedure
from app.hybrid_retriever import hybrid_retrieve
from app.llm import ask_llm
# -----------------------------------------------------------
# FORMAT CONTEXT
# -----------------------------------------------------------
def format_context(items):
    if not items:
        return ""
    lines = []
    for item in items:
        t = item["type"]

        if t == "procedure_steps":
            lines.append(f"=== Procedure: {item['procedure']} ===")
            for s in item["steps"]:
                tools = ", ".join(s["tools"]) if s["tools"] else "none"
                parts = ", ".join(s["parts"]) if s["parts"] else "none"
                specs = ", ".join(s["specs"]) if s["specs"] else "none"
                lines.append(
                    f"Step {s['step_num']}: {s['text']}\n"
                    f"  Tools: {tools}\n"
                    f"  Parts: {parts}\n"
                    f"  Specs: {specs}"
                )

        elif t == "resource":
            lines.append(f"=== Resources for {item['procedure']} ===")
            lines.append(f"Tools: {', '.join(item['tools']) or 'none'}")
            lines.append(f"Parts: {', '.join(item['parts']) or 'none'}")
            lines.append(f"Specs: {', '.join(item['specs']) or 'none'}")

        elif t == "procedure_list":
            lines.append(f"=== Procedures for {item['source']} '{item['key']}' ===")
            for p in item["procedures"]:
                lines.append(f"- {p}")

    return "\n\n".join(lines)

# -----------------------------------------------------------
# THE CHAIN
# -----------------------------------------------------------
SYSTEM_PROMPT = """You are a strict manufacturing knowledge assistant.

RULES:
1. You must answer using ONLY the information explicitly stated in the provided context below.
2. Do NOT use any outside knowledge, even if you know it to be true.
3. If the context does not contain the exact answer, reply with exactly: "I don't have information about that in the knowledge base."
4. Keep answers concise and factual.
"""

def answer(query: str, top_k: int = 5, min_score: float = 0.50):
    from app.router import classify
    
    # --- NEW: Handle conversation ---
    classification = classify(query)
    if classification["intent"] == "conversation":
        memory.add_turn("user", query)
        reply = ask_llm(
            "You are a friendly assistant for a manufacturing knowledge base. "
            "You ONLY have access to SOPs for CNC tool changes, Press calibration, Hydraulic hose replacement, and Safety checks. "
            "If the user asks what you can do, mention ONLY those four areas. "
            "Keep responses brief and conversational.",
            query
        )
        memory.add_turn("bot", reply)
        return {"answer": reply, "sources": []}
    # --------------------------------
   

    # If we're in a procedure, delegate to the procedure flow
    if memory.get_state()["in_procedure"]:
        result = handle_in_procedure(query)
        memory.add_turn("bot", result["answer"])
        return result

    # Otherwise: normal flow
    items = hybrid_retrieve(query, top_k=top_k, min_score=min_score)

    if not items:
        reply = "I don't have information about that in the knowledge base."
        memory.add_turn("bot", reply)
        return {"answer": reply, "sources": []}

    # If the first item is a full procedure, start tracking it
    if items[0]["type"] == "procedure_steps":
        proc_name = items[0]["procedure"]
        steps = [s["text"] for s in items[0]["steps"]]
        memory.start_procedure(proc_name, steps)

    context = format_context(items)
    user_prompt = f"""Context:
{context}

Question: {query}
"""

    reply = ask_llm(SYSTEM_PROMPT, user_prompt)

    # Refusal check
    refusal_marker = "I don't have information about that"
    if refusal_marker.lower() in reply.lower():
        memory.add_turn("bot", reply)
        return {"answer": reply, "sources": []}

    memory.add_turn("bot", reply)
    return {"answer": reply, "sources": items}
# -----------------------------------------------------------
# CLI
# -----------------------------------------------------------
if __name__ == "__main__":
    query = "what torque does the hydraulic hose need?"
    print(f"Q: {query}\n")

    result = answer(query)

    print("ANSWER:")
    print(result["answer"])
    print("\nSOURCES:")
    for s in result["sources"]:
        print(f"  {s['procedure']} — Step {s['step_num']} (score {s['score']})")