"""
BrainyWorks – RAG Engine
Retrieves relevant context from the knowledge base using vector similarity.
Returns top 5 relevant documents.
"""

import logging
from typing import List, Dict, Any
from app.core.database import get_db
from app.ai.embeddings import generate_embedding, cosine_similarity

logger = logging.getLogger(__name__)

class RAGEngine:
    def __init__(self):
        self.db = get_db()

    async def get_context(self, query: str, tenant_id: str, limit: int = 5) -> str:
        """
        Retrieves top 5 relevant knowledge base documents.
        """
        try:
            # 1. Generate Query Embedding
            query_vector = generate_embedding(query)
            
            # 2. Fetch Embeddings for Tenant
            cursor = self.db.embeddings.find({"tenant_id": tenant_id})
            embeddings = await cursor.to_list(length=2000)
            
            if not embeddings:
                return "No relevant knowledge base documents found."
            
            # 3. Calculate Similarities
            scored_docs = []
            for emb in embeddings:
                score = cosine_similarity(query_vector, emb["vector"])
                scored_docs.append({
                    "doc_id": emb["doc_id"],
                    "score": score
                })
                
            # 4. Sort and Take Top 5
            scored_docs.sort(key=lambda x: x["score"], reverse=True)
            top_docs = scored_docs[:limit]
            
            # 5. Retrieve Document Content
            context_chunks = []
            for doc_info in top_docs:
                doc = await self.db.knowledge_base_docs.find_one({"_id": doc_info["doc_id"]})
                if doc and doc.get("content"):
                    context_chunks.append(f"Source: {doc.get('title', 'Unknown')}\nContent: {doc['content']}")
                    
            if not context_chunks:
                return "No relevant knowledge found."
                
            return "\n\n---\n\n".join(context_chunks)
            
        except Exception as e:
            logger.error(f"RAG Engine Error: {e}")
            return "Error retrieving knowledge base context."

# Singleton instance
rag_engine = RAGEngine()
