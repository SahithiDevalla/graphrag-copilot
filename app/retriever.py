# -----------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------
from app.semantic_search import semantic_search
from app.graph import run_query

# -----------------------------------------------------------
# RETRIEVE
# -----------------------------------------------------------
def retrieve(query: str, top_k: int = 5, min_score: float = 0.55):
    # Step 1: vector search — find relevant steps
    steps = semantic_search(query, top_k=top_k, min_score=min_score)

    if not steps:
        return []

    # Step 2: graph expand — for each step, fetch its neighborhood
    expanded = []
    for s in steps:
        context = run_query(
            """
            MATCH (s:Step {procedure: $procedure, step_num: $step_num})
            OPTIONAL MATCH (p:Procedure {name: $procedure})-[:PERFORMED_ON]->(m:Machine)
            OPTIONAL MATCH (s)-[:USES_TOOL]->(t:Tool)
            OPTIONAL MATCH (s)-[:INVOLVES_PART]->(part:Part)
            OPTIONAL MATCH (s)-[:HAS_SPEC]->(spec:Spec)
            RETURN s.procedure      AS procedure,
                   s.step_num       AS step_num,
                   s.text           AS text,
                   m.name           AS machine,
                   collect(DISTINCT t.name)    AS tools,
                   collect(DISTINCT part.name) AS parts,
                   collect(DISTINCT spec.value) AS specs
            """,
            {"procedure": s["procedure"], "step_num": s["step_num"]},
        )
        row = context[0]
        row["score"] = s["score"]
        expanded.append(row)

    return expanded