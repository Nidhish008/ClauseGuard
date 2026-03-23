
import json
import os
from typing import Dict, List

STORAGE_DIR = "storage"


def _ensure_dir():
    """Create storage directory if it doesn't exist."""
    if not os.path.exists(STORAGE_DIR):
        os.makedirs(STORAGE_DIR)


def save_chunks(session_id: str, chunks: List[Dict]) -> bool:
    """Save chunks with embeddings to disk."""
    _ensure_dir()
    filepath = os.path.join(STORAGE_DIR, f"{session_id}_chunks.json")
    try:
        with open(filepath, "w") as f:
            json.dump(chunks, f)
        return True
    except Exception as e:
        print(f"Failed to save chunks for {session_id}: {e}")
        return False


def load_chunks(session_id: str) -> List[Dict]:
    """Load chunks with embeddings from disk."""
    filepath = os.path.join(STORAGE_DIR, f"{session_id}_chunks.json")
    try:
        if os.path.exists(filepath):
            with open(filepath, "r") as f:
                return json.load(f)
    except Exception as e:
        print(f"Failed to load chunks for {session_id}: {e}")
    return []


def delete_chunks(session_id: str) -> bool:
    """Delete chunks file for session."""
    filepath = os.path.join(STORAGE_DIR, f"{session_id}_chunks.json")
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
        return True
    except Exception as e:
        print(f"Failed to delete chunks for {session_id}: {e}")
        return False
