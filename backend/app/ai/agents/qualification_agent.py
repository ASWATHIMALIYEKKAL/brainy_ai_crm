"""
BrainyWorks – Qualification Agent
Scores leads 0-100 using Groq LLM and updates MongoDB.
"""

import logging
from datetime import datetime
from bson import ObjectId
from app.ai import groq_client

logger = logging.getLogger(__name__)


async def qualify_lead(db, lead_id: str, tenant_id: str) -> dict:
    """
    Qualify a lead by scoring with AI. Updates the lead document in MongoDB.
    Returns: {score, conversion_probability, recommendation, reasoning}
    """
    # ... (Old implementation remains available for backward compatibility if needed, 
    # but we'll focus on the new conversation-based analysis below)
    lead = await db.leads.find_one({"_id": ObjectId(lead_id), "tenant_id": tenant_id})
    if not lead:
        return {"score": 0}
    
    lead_data = {
        "name": lead.get("name", ""),
        "email": lead.get("email", ""),
        "phone": lead.get("phone", ""),
        "source": lead.get("source", ""),
        "tags": lead.get("tags", []),
        "custom_fields": lead.get("custom_fields", {}),
    }
    result = await groq_client.score_lead(lead_data)
    
    await db.leads.update_one(
        {"_id": ObjectId(lead_id)},
        {"$set": {
            "score": result.get("score", 50),
            "conversion_probability": result.get("conversion_probability", 0.5),
            "ai_recommendation": result.get("recommendation", "nurture"),
            "ai_reasoning": result.get("reasoning", ""),
            "status": "contacted",
            "updated_at": datetime.utcnow(),
        }}
    )
    return result

async def analyze_and_qualify(db, lead_id: str, tenant_id: str) -> dict:
    """
    Perform deep qualification by analyzing last 20 messages.
    Updates budget, timeline, and other specific fields.
    """
    lead = await db.leads.find_one({"_id": ObjectId(lead_id), "tenant_id": tenant_id})
    if not lead:
        logger.error(f"Lead {lead_id} not found for qualification")
        return {}

    # Fetch last 20 messages for this lead across all conversations
    messages_cursor = db.messages.find(
        {"lead_id": ObjectId(lead_id)},
        sort=[("created_at", 1)]
    ).limit(20)
    
    history = await messages_cursor.to_list(length=20)
    
    if not history:
        # Fallback to basic profile scoring if no messages
        return await qualify_lead(db, lead_id, tenant_id)

    # Format history for analysis
    conv_text = ""
    for msg in history:
        sender = "AI" if msg["sender"] in ["ai", "agent"] else "Lead"
        conv_text += f"{sender}: {msg['content']}\n"

    # Deep extract via Groq
    qual_data = await groq_client.extract_qualification_data(conv_text)
    
    # Calculate new score
    current_score = lead.get("score", 50)
    new_score = max(0, min(100, current_score + qual_data.get("score_adjustment", 0)))
    
    # Update lead fields
    update_doc = {
        "budget": qual_data.get("budget"),
        "timeline": qual_data.get("timeline"),
        "requirement": qual_data.get("requirement"),
        "interest_level": qual_data.get("interest_level"),
        "intent": qual_data.get("intent"),
        "qualification_status": qual_data.get("qualification_status"),
        "score": new_score,
        "updated_at": datetime.utcnow()
    }
    
    # If high interest, move to qualified status
    if qual_data.get("qualification_status") == "qualified" or new_score > 75:
        update_doc["status"] = "qualified"

    await db.leads.update_one(
        {"_id": ObjectId(lead_id)},
        {"$set": update_doc}
    )

    logger.info(f"Lead {lead_id} deep-qualified: status={update_doc.get('status')}, score={new_score}")
    return qual_data
