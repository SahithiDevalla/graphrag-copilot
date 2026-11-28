from app.semantic_search import semantic_search
from app.reranker import rerank


query = "how do I change a tool holder?"

# Step 1: vector search (bi-encoder)
candidates = semantic_search(query, top_k=10, min_score=0.0)

# Note: min_score=0.0 so we get *all* candidates from top 10
# We're testing the reranker, so we don't want to pre-filter

print(f"Got {len(candidates)} candidates from vector search:\n")
for i, c in enumerate(candidates, 1):
    print(f"  {i}. [{c['score']:.4f}] {c['procedure']} — Step {c['step_num']}: {c['text']}")

# Step 2: rerank (cross-encoder)
print("\nAfter reranking:\n")
reranked = rerank(query, candidates, top_k=5)
for i, c in enumerate(reranked, 1):
    print(f"  {i}. [rerank={c['rerank_score']:.4f}] {c['procedure']} — Step {c['step_num']}: {c['text']}")