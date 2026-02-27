"""
BrainyWorks – Text Embedding Generator
Uses Sentence Transformers to generate vector embeddings for RAG.
"""

import logging
import numpy as np
from typing import List
from app.core.config import settings

logger = logging.getLogger(__name__)

# Lazy-loaded model to avoid startup delay
_model = None


def get_model():
    """Lazily load Sentence Transformers model on first use."""
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
            _model = SentenceTransformer(settings.EMBEDDING_MODEL)
            logger.info("Embedding model loaded.")
        except ImportError:
            logger.error("sentence-transformers not installed. RAG features won't work.")
            raise
    return _model


def generate_embedding(text: str) -> List[float]:
    """
    Generate a dense vector embedding for text.
    Returns a list of floats (384-dim for all-MiniLM-L6-v2).
    """
    model = get_model()
    embedding = model.encode(text, convert_to_numpy=True)
    return embedding.tolist()


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    Split text into overlapping chunks for embedding.
    chunk_size: approximate character size of each chunk
    overlap: characters to overlap between consecutive chunks
    """
    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        # Try to break at sentence boundary
        if end < text_length:
            last_period = text.rfind(".", start, end)
            if last_period > start:
                end = last_period + 1
        
        chunks.append(text[start:end].strip())
        
        # Ensure we always move forward
        new_start = end - overlap
        if new_start <= start:
            start = end
        else:
            start = new_start

    return [c for c in chunks if len(c) > 20]  # Filter tiny chunks


def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Compute cosine similarity between two embedding vectors."""
    a = np.array(vec1)
    b = np.array(vec2)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))
