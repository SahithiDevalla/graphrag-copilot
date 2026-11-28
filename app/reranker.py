from sentence_transformers import CrossEncoder
from app.config import RERANKER_MODEL
import math

_model = None


def get_reranker():  #Lazy loader — only loads when first needed, then reuses for all calls
    global _model
    if _model is None:
        print(f"Loading reranker: {RERANKER_MODEL}")
        _model = CrossEncoder(RERANKER_MODEL)
    return _model


def _sigmoid(x: float) -> float:
    """Convert a raw logit into a 0-1 probability."""
    return 1.0 / (1.0 + math.exp(-x))

def rerank(query: str, candidates: list, top_k: int = 5): 
    """
    candidates: list of dicts, each must have a "text" field.
    Returns: same list, sorted by reranker score, truncated to top_k,
             with a "rerank_score" field added.
    """
    if not candidates:
        return []

    model = get_reranker()

    # Build (query, candidate_text) pairs
    pairs = [(query, c["text"]) for c in candidates] #cross-encoder takes pairs

    # Score all pairs
    scores = model.predict(pairs)   #Higher score = more relevant

    # Attach scores, sort, truncate
    for c, s in zip(candidates, scores):
        c["rerank_score"] = _sigmoid(float(s))

    ranked = sorted(candidates, key=lambda x: x["rerank_score"], reverse=True) #sort by score, highest first
    return ranked[:top_k]