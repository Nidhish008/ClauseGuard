from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')

def embed_text(text: str) -> list:
    """Generate embedding for text chunk."""
    return model.encode(text).tolist()

def embed_query(question: str) -> list:
    """Generate embedding for question."""
    return model.encode(question).tolist()

def cosine_similarity(vec1: list, vec2: list) -> float:
    import numpy as np
    a = np.array(vec1)
    b = np.array(vec2)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))