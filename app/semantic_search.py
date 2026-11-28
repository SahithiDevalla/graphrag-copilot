# -----------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------
from app.graph import run_query
from app.embeddings import embed_text

# -----------------------------------------------------------
# THE FUNCTION
# -----------------------------------------------------------
from app.reranker import rerank


def semantic_search(query: str, top_k: int = 5, min_score: float = 0.0,
                     use_reranker: bool = True):
    # Step 1: vector search retrieves MORE candidates than needed
    fetch_k = max(top_k * 4, 20)   # get 4x, minimum 20

    query_vec = embed_text(query)
    candidates = run_query(
        """
        CALL db.index.vector.queryNodes('step_embedding', $top_k, $query_vec)
        YIELD node AS step, score
        WHERE score >= $min_score
        RETURN step.procedure AS procedure,
               step.step_num AS step_num,
               step.text AS text,
               step.enriched_text AS enriched_text,
               score
        """,
        {"top_k": fetch_k, "query_vec": query_vec, "min_score": min_score},
    )

    if not candidates:
        return []

    # Step 2: rerank if enabled
    if use_reranker:
        reranked = rerank(query, candidates, top_k=top_k)
        return reranked

    return candidates[:top_k]

# -----------------------------------------------------------
# CLI DEMO
# -----------------------------------------------------------
if __name__ == "__main__":
    query = "how do I change a tool holder?"
    print(f"Query: {query}\n")

    results = semantic_search(query, top_k=5)
    for i, r in enumerate(results, 1):
        print(f"#{i}  score={r['score']:.4f}")
        print(f"     {r['procedure']} — Step {r['step_num']}")
        print(f"     {r['text']}\n")
