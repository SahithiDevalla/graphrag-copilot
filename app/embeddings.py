from sentence_transformers import SentenceTransformer
from app.config import EMBEDDING_MODEL

_model = None


def get_model(): #Lazy loader — only loads when first needed
    global _model   #Tells Python we're modifying the module-level variable
    if _model is None:
        print(f"Loading embedding model: {EMBEDDING_MODEL}")
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def embed_text(text: str):
    model = get_model()
    vec = model.encode(text, normalize_embeddings=True) #Convert text → vector,
                            #Scales vector to length 1, so cosine similarity = dot product. Faster + cleaner.
    return vec.tolist()


def embed_texts(texts):
    model = get_model()
    vecs = model.encode(texts, normalize_embeddings=True)
    return [v.tolist() for v in vecs] #Convert numpy array → plain Python list (Neo4j can't store numpy)