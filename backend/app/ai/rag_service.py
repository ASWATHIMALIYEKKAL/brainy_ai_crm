"""
BrainyWorks – RAG Pipeline Service
Handles document chunking, embedding storage, and semantic similarity search.
"""

import logging
from datetime import datetime
from typing import List, Dict
from bson import ObjectId
from app.ai.embeddings import generate_embedding, chunk_text, cosine_similarity

logger = logging.getLogger(__name__)


async def index_document(db, doc_id: str, content: str, tenant_id: str) -> int:
    """
    Chunk a document's content, generate embeddings, and store in MongoDB.
    Returns the number of chunks created.
    """
    # Delete old embeddings for this doc (re-indexing)
    await db.embeddings.delete_many({"doc_id": ObjectId(doc_id)})

    chunks = chunk_text(content)
    embeddings_to_insert = []

    for i, chunk in enumerate(chunks):
        try:
            embedding_vector = generate_embedding(chunk)
            embeddings_to_insert.append({
                "doc_id": ObjectId(doc_id),
                "tenant_id": tenant_id,
                "chunk_text": chunk,
                "chunk_index": i,
                "embedding": embedding_vector,
                "created_at": datetime.utcnow(),
            })
        except Exception as e:
            logger.error(f"Failed to embed chunk {i} of doc {doc_id}: {e}")

    if embeddings_to_insert:
        await db.embeddings.insert_many(embeddings_to_insert)

    logger.info(f"Indexed {len(embeddings_to_insert)} chunks for doc {doc_id}")
    return len(embeddings_to_insert)


async def similarity_search(
    db,
    query: str,
    tenant_id: str,
    top_k: int = 5
) -> List[Dict]:
    """
    Find the most semantically similar document chunks to the query.
    Uses in-memory cosine similarity (works without Atlas Vector Search).
    Returns list of {chunk_text, score, doc_id} dicts.
    """
    query_embedding = generate_embedding(query)

    cursor = db.embeddings.find({"tenant_id": tenant_id}, {"chunk_text": 1, "embedding": 1, "doc_id": 1})
    all_embeddings = await cursor.to_list(length=500)
    
    logger.info(f"Similarity search for tenant {tenant_id}: found {len(all_embeddings)} potential chunks")

    if not all_embeddings:
        return []

    # Score each chunk
    scored = []
    for emb in all_embeddings:
        score = cosine_similarity(query_embedding, emb["embedding"])
        scored.append({
            "chunk_text": emb["chunk_text"],
            "score": score,
            "doc_id": str(emb["doc_id"]),
        })

    # Sort by score descending and return top_k
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]


async def build_rag_context(db, query: str, tenant_id: str, top_k: int = 3) -> str:
    """
    Build a context string from top RAG results for injection into LLM prompt.
    """
    results = await similarity_search(db, query, tenant_id, top_k)
    if not results:
        return ""

    context_parts = []
    for i, r in enumerate(results, 1):
        context_parts.append(f"[{i}] {r['chunk_text']}")

    return "\n\n".join(context_parts)
