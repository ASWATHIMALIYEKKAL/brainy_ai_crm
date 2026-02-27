"""
BrainyWorks – Conversation Memory Manager
Manages short-term (recent chat history) and long-term (summaries) memory for leads.
"""

import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from app.core.database import get_db
from app.services.ai.llm_provider import ai_provider

logger = logging.getLogger(__name__)

class MemoryManager:
    def __init__(self):
        self.db = get_db()

    async def get_short_term_memory(self, conversation_id: Any, limit: int = 10) -> List[Dict[str, str]]:
        """Retrieve the last N messages from a conversation."""
        try:
            cursor = self.db.messages.find(
                {"conversation_id": conversation_id}
            ).sort("created_at", -1).limit(limit)
            
            messages = await cursor.to_list(length=limit)
            # Reverse to get chronological order
            messages.reverse()
            
            return [
                {"role": msg.get("role", "user"), "content": msg.get("content", "")}
                for msg in messages
            ]
        except Exception as e:
            logger.error(f"Error fetching short-term memory: {e}")
            return []

    async def get_long_term_summary(self, lead_id: Any) -> str:
        """Retrieve the AI summary for a lead."""
        try:
            lead = await self.db.leads.find_one({"_id": lead_id})
            return lead.get("ai_summary", "No prior history recorded.") if lead else ""
        except Exception as e:
            logger.error(f"Error fetching long-term summary: {e}")
            return ""

    async def update_lead_summary(self, lead_id: Any, new_messages: List[Dict[str, str]]):
        """Update the lead summary using AI based on the latest messages."""
        try:
            current_summary = await self.get_long_term_summary(lead_id)
            chat_text = "\n".join([f"{m['role']}: {m['content']}" for m in new_messages])
            
            prompt = f"""
            Update the lead summary based on the recent conversation interaction.
            
            Current Summary:
            {current_summary}
            
            Recent Interaction:
            {chat_text}
            
            Requirements:
            - Provide a concise 3-4 sentence summary.
            - Focus on key needs, interests, and next steps.
            - Maintain an objective tone.
            """
            
            new_summary = await ai_provider.generate(
                prompt=prompt,
                system_prompt="You are a CRM data specialist. Summarize lead interactions accurately.",
                retries=2
            )
            
            if new_summary:
                await self.db.leads.update_one(
                    {"_id": lead_id},
                    {"$set": {"ai_summary": new_summary, "updated_at": datetime.utcnow()}}
                )
        except Exception as e:
            logger.error(f"Error updating lead summary: {e}")

# Singleton instance
memory_manager = MemoryManager()
