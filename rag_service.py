import os
from typing import Dict, List

from dotenv import load_dotenv
from google import genai

from config import CHUNK_SIZE, CHUNK_OVERLAP, TOP_K_RETRIEVE
from embedder import embed_text, embed_query, cosine_similarity

load_dotenv()

MODEL_NAME = "gemini-2.5-flash"
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def chunk_text(text: str, chunk_size: int = None, overlap: int = None) -> List[Dict]:
    """Split text into chunks and embed each chunk."""
    if chunk_size is None:
        chunk_size = CHUNK_SIZE
    if overlap is None:
        overlap = CHUNK_OVERLAP

    value = (text or "").strip()
    if not value:
        return []

    chunks = []
    start = 0
    idx = 1

    while start < len(value):
        end = min(len(value), start + chunk_size)
        piece = value[start:end].strip()
        if piece:
            embedding = embed_text(piece)
            chunks.append({
                "chunk_id": idx,
                "text": piece,
                "start": start,
                "end": end,
                "embedding": embedding,
            })
            idx += 1

        if end >= len(value):
            break
        start = max(0, end - overlap)

    return chunks


def retrieve_relevant_chunks(question: str, chunks: List[Dict], top_k: int = None) -> List[Dict]:
    """Retrieve top-k chunks most similar to question using embeddings."""
    if top_k is None:
        top_k = TOP_K_RETRIEVE

    if not chunks:
        return []

    q_embedding = embed_query(question)

    scored = []
    for chunk in chunks:
        chunk_embedding = chunk.get("embedding", [])
        if not chunk_embedding:
            continue

        score = cosine_similarity(q_embedding, chunk_embedding)
        scored.append((score, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [chunk for score, chunk in scored[:top_k]]


def answer_with_context(question: str, chunks: List[Dict]) -> Dict:
    """Use Gemini to answer question from context chunks."""
    if not chunks:
        return {"success": False, "error": "No context available."}

    context_blocks = []
    for chunk in chunks:
        context_blocks.append(f"[Chunk {chunk['chunk_id']}]\n{chunk['text']}")

    prompt = (
        "You are a legal contract assistant. Answer the user's question ONLY from the provided context. "
        "If the answer is not present in the context, respond with: 'I could not find that in this contract.' "
        "Be concise and practical in your answer.\n\n"
        f"CONTEXT:\n{chr(10).join(context_blocks)}\n\n"
        f"QUESTION: {question}"
    )

    try:
        response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
        answer = (response.text or "").strip()
        citations = [c["chunk_id"] for c in chunks]

        return {
            "success": True,
            "data": {
                "answer": answer,
                "citations": citations,
            },
        }
    except Exception as e:
        return {"success": False, "error": f"RAG answer failed: {e}"}