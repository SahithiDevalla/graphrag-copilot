from app.embeddings import embed_text, embed_texts
import math


def cosine(a, b):
    # With normalized vectors, cosine similarity = dot product
    return sum(x * y for x, y in zip(a, b))


texts = [
    "torque spec for M8 bolt",
    "tightening M8 bolts",
    "recipe for pasta",
]

vecs = embed_texts(texts)

print(f"Vector length: {len(vecs[0])}\n")
print(f"Similar pair:    {cosine(vecs[0], vecs[1]):.4f}")
print(f"Unrelated pair:  {cosine(vecs[0], vecs[2]):.4f}")