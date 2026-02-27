"""
BrainyWorks – AI Conversation Manager
Orchestrates the conversation flow: Storage, RAG, Memory, Sentiment, and AI completion.
"""

import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from bson import ObjectId
from app.core.database import get_db
from app.services.ai.llm_provider import ai_provider
from app.services.conversation.memory_manager import memory_manager
from app.services.conversation.rag_engine import rag_engine

logger = logging.getLogger(__name__)

class ConversationManager:
    def __init__(self):
        self.db = get_db()

    async def handle_chat(
        self, 
        conversation_id: str, 
        user_message: str, 
        tenant_id: str
    ) -> Dict[str, Any]:
        """
        Processes a chat message from user and generates an AI reply.
        Follows the 10-step flow required for the AI brain.
        """
        try:
            conv_oid = ObjectId(conversation_id)
            
            # 1. Store User Message
            user_msg_doc = {
                "conversation_id": conv_oid,
                "role": "user",
                "content": user_message,
                "created_at": datetime.utcnow()
            }
            await self.db.messages.insert_one(user_msg_doc)
            
            # 2. Get Conversation & Lead Details
            conv = await self.db.conversations.find_one({"_id": conv_oid})
            if not conv:
                raise Exception("Conversation not found")
            
            lead_id = conv.get("lead_id")
            
            # 3. Fetch History (Short-term memory: last 10 messages)
            history = await memory_manager.get_short_term_memory(conv_oid, limit=10)
            
            # 4. Fetch Lead Summary (Long-term memory)
            summary = ""
            if lead_id:
                summary = await memory_manager.get_long_term_summary(lead_id)
                
            # 5. RAG: Retrieve context (Top 5 KnowledgeBaseDocs)
            kb_context = await rag_engine.get_context(user_message, tenant_id, limit=5)
            
            # 6. Sentiment Detection
            sentiment = await self._detect_sentiment(user_message)
            
            # 7. Build Structured System Prompt
            system_prompt = f"""
            You are a senior AI sales representative for BrainyWorks AI Sales Operating System.
            
            Business Context & Lead Summary:
            {summary}
            
            Knowledge Base Context:
            {kb_context}
            
            User Message Sentiment: {sentiment}
            
            Guidelines:
            - Provide helpful, professional, and concise answers based on the context.
            - If the context doesn't have the answer, politely offer to have a human follow up.
            - Maintain a helpful tone that aligns with detected sentiment.
            """
            
            # 8. Send to LLMProvider (Step 7: Send to LLMProvider)
            ai_reply_text = await ai_provider.generate(
                prompt=user_message,
                system_prompt=system_prompt,
                temperature=0.7
            )
            
            # 9. Store AI Response
            ai_msg_doc = {
                "conversation_id": conv_oid,
                "role": "assistant",
                "content": ai_reply_text,
                "created_at": datetime.utcnow()
            }
            await self.db.messages.insert_one(ai_msg_doc)
            
            # 10. Update Lead Summary (Long-term memory maintenance)
            if lead_id:
                await memory_manager.update_lead_summary(lead_id, history + [user_msg_doc, ai_msg_doc])
            
            return {
                "status": "success",
                "reply": ai_reply_text,
                "sentiment": sentiment,
                "timestamp": datetime.utcnow()
            }

        except Exception as e:
            logger.error(f"Conversation Manager Error: {e}")
            return {
                "status": "error",
                "message": str(e)
            }

    async def _detect_sentiment(self, text: str) -> str:
        """Analyze message sentiment using AI."""
        try:
            prompt = f"Analyze the sentiment of this sales lead message: '{text}'. Respond with ONE word only: POSITIVE, NEUTRAL, or NEGATIVE."
            result = await ai_provider.generate(prompt, temperature=0.1)
            return result.strip().upper()
        except:
            return "NEUTRAL"

# Singleton instance
conversation_manager = ConversationManager()
