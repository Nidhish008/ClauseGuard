"""Configuration for RAG backend."""

SESSION_TTL = 600  
CHUNK_SIZE = 1000  # characters per chunk
CHUNK_OVERLAP = 150  # overlap between chunks
TOP_K_RETRIEVE = 4  # default chunks to retrieve
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
EMBEDDING_MODEL = "all-MiniLM-L6-v2"