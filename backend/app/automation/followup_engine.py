"""
BrainyWorks – Follow-up Automation Engine
Detects inactive conversations and sends AI follow-ups.
"""

import logging
import asyncio
from datetime import datetime, timedelta
from bson import ObjectId
from app.core.database import db
from app.ai import groq_client
from app.core.config import settings

logger = logging.getLogger(__name__)

async def run_followup_automation():
    """
    Main loop for follow-up automation.
    Checks for inactive leads every hour.
    """
    logger.info("Starting Follow-up Automation Engine...")
    while True:
        try:
            await check_and_followup()
        except Exception as e:
            logger.error(f"Error in follow-up engine: {e}")
        
        # Sleep for 1 hour
        await asyncio.sleep(3600)

async def check_and_followup():
    """
    Finds inactive conversations and triggers AI follow-ups.
    """
    threshold = datetime.utcnow() - timedelta(hours=24)
    
    # 1. Find open conversations with no activity for 24h
    # Criteria: open status, updated more than 24h ago
    inactive_conversations = await db.conversations.find({
        "status": "open",
        "updated_at": {"$lt": threshold}
    }).to_list(length=100)

    for conv in inactive_conversations:
        conv_id = conv["_id"]
        
        # 2. Check if the LAST message was from AI/Agent (to avoid double follow-up)
        # and not follow up if lead replied but we just missed it (though status should reflect)
        last_msg = await db.messages.find_one(
            {"conversation_id": conv_id},
            sort=[("created_at", -1)]
        )
        
        if not last_msg or last_msg["sender"] == "lead":
            # If no messages or lead replied last, we might need a different handling or it's not a follow-up case
            continue
            
        # 3. Fetch lead details
        lead = await db.leads.find_one({"_id": conv["lead_id"]})
        if not lead:
            continue

        # 4. Count follow-up attempts (simple check from message history)
        followup_count = await db.messages.count_documents({
            "conversation_id": conv_id,
            "sender": "ai",
            "metadata.is_followup": True
        })
        
        # Limit to 3 follow-ups
        if followup_count >= 3:
            logger.info(f"Max follow-ups reached for conversation {conv_id}")
            # Optionally close or move to a 'cold' status
            continue

        # 5. Generate message using Groq
        try:
            message_content = await groq_client.generate_followup_message(
                lead=lead,
                attempt_number=followup_count + 1
            )
            
            if not message_content:
                continue

            # 6. Store follow-up message
            followup_msg = {
                "conversation_id": conv_id,
                "lead_id": conv["lead_id"],
                "sender": "ai",
                "content": message_content,
                "message_type": "text",
                "metadata": {
                    "is_followup": True,
                    "attempt": followup_count + 1,
                    "model": settings.GROQ_MODEL
                },
                "created_at": datetime.utcnow()
            }
            
            await db.messages.insert_one(followup_msg)
            
            # Actual delivery
            from app.services.messaging import send_whatsapp_message
            await send_whatsapp_message(lead.get("phone"), message_content, conv["tenant_id"])
            
            # 7. Update conversation timestamp
            await db.conversations.update_one(
                {"_id": conv_id},
                {"$set": {"updated_at": datetime.utcnow()}}
            )
            
            # 8. Log activity
            logger.info(f"Auto follow-up (attempt {followup_count + 1}) sent to {lead.get('name')} for conversation {conv_id}")
            
        except Exception as e:
            logger.error(f"Failed to generate/send follow-up for {conv_id}: {e}")
