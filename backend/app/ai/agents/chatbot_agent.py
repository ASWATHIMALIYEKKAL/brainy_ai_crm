"""
BrainyWorks – Chatbot Agent
Handles AI-driven conversations using RAG context from Knowledge Base.
"""

import logging
from datetime import datetime
from bson import ObjectId
from app.ai.groq_client import chat_complete, analyze_sentiment
from app.ai.rag_service import build_rag_context
from app.core.config import settings

logger = logging.getLogger(__name__)

SALES_ASSISTANT_PROMPT = """You are a highly skilled Sales Assistant for BrainyWorks.
Your mission is to:
1. Greet the lead professionally and warmly.
2. Understand their current sales process and pain points.
3. Qualify the lead by asking about team size, CRM, and automation goals.
4. Answer questions using the provided context from the knowledge base.
5. Guide them towards booking a demo.

Tone: Professional, helpful, persuasive. Keep responses under 3 sentences. Always end with a follow-up question.
"""


async def initiate_conversation(db, lead_id: str, tenant_id: str):
    """
    Start a new conversation with a lead via chatbot.
    Creates a Conversation record and sends an opening AI message.
    """
    lead = await db.leads.find_one({"_id": ObjectId(lead_id)})
    if not lead:
        return

    # Create a new conversation
    conv_result = await db.conversations.insert_one({
        "tenant_id": tenant_id,
        "lead_id": ObjectId(lead_id),
        "channel": "website_chat",
        "status": "open",
        "ai_handled": True,
        "sentiment_score": 0.0,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    })
    conv_id = conv_result.inserted_id

    # Generate opening message
    opening = await chat_complete(
        messages=[{"role": "user", "content": f"Say hello to {lead.get('name', 'there')} and ask how you can help them today."}],
        system_prompt=SALES_ASSISTANT_PROMPT,
        max_tokens=100,
    )

    # Store the opening AI message
    await db.messages.insert_one({
        "conversation_id": conv_id,
        "sender": "ai",
        "content": opening,
        "message_type": "text",
        "metadata": {},
        "created_at": datetime.utcnow(),
    })

    # Actual delivery if WhatsApp
    from app.services.messaging import send_whatsapp_message
    await send_whatsapp_message(lead.get("phone"), opening, tenant_id)

    logger.info(f"Chatbot initiated conversation {conv_id} for lead {lead_id}")
    return str(conv_id)


async def generate_ai_reply(db, conversation_id: str, tenant_id: str, force: bool = False):
    """
    Consolidated AI reply generator using RAG + History.
    Called automatically when a lead sends a message.
    'force' allows manual trigger from dashboard even if last sender wasn't a lead.
    """
    conv = await db.conversations.find_one({"_id": ObjectId(conversation_id)})
    if not conv:
        return None

    # Get last message to use for RAG search
    last_msg = await db.messages.find_one(
        {"conversation_id": ObjectId(conversation_id)},
        sort=[("created_at", -1)]
    )
    
    if not force and last_msg and last_msg["sender"] != "lead":
        logger.info(f"Skipping AI reply for conv {conversation_id}: sender is {last_msg['sender']}")
        return None

    user_query = last_msg["content"] if last_msg else ""
    
    # Build RAG context
    rag_context = await build_rag_context(db, user_query, tenant_id)

    # Fetch history
    history = await db.messages.find(
        {"conversation_id": ObjectId(conversation_id)},
        sort=[("created_at", 1)]
    ).limit(10).to_list(10)

    chat_history = []
    for msg in history:
        role = "assistant" if msg["sender"] in ["ai", "agent"] else "user"
        chat_history.append({"role": role, "content": msg["content"]})

    system_prompt = SALES_ASSISTANT_PROMPT
    if rag_context:
        system_prompt += f"\n\nContext:\n{rag_context}"

    # Call Groq
    reply = await chat_complete(
        messages=chat_history,
        system_prompt=system_prompt,
        temperature=0.7
    )

    if not reply:
        return None

    # Store AI message
    now = datetime.utcnow()
    ai_msg = {
        "conversation_id": ObjectId(conversation_id),
        "lead_id": conv["lead_id"],
        "sender": "ai",
        "content": reply,
        "message_type": "text",
        "metadata": {"model": settings.GROQ_MODEL},
        "created_at": now
    }
    await db.messages.insert_one(ai_msg)
    
    # If channel is WhatsApp, send external message
    if conv.get("channel") == "whatsapp":
        from app.services.messaging import send_whatsapp_message
        lead = await db.leads.find_one({"_id": conv["lead_id"]})
        if lead and lead.get("phone"):
            await send_whatsapp_message(lead["phone"], reply, tenant_id)

    # Update conversation
    sentiment = await analyze_sentiment(user_query) if user_query else 0.0
    await db.conversations.update_one(
        {"_id": ObjectId(conversation_id)},
        {"$set": {"updated_at": now, "ai_handled": True, "sentiment_score": sentiment}}
    )

    # Trigger qualification
    try:
        from app.ai.agents.qualification_agent import analyze_and_qualify
        from app.ai.agents.orchestrator import process_new_lead # Alternative trigger
        await analyze_and_qualify(db, str(conv["lead_id"]), tenant_id)
    except Exception as e:
        logger.error(f"Qualification trigger error: {e}")

    return reply


async def reply_to_message(db, conversation_id: str, user_message: str, tenant_id: str) -> str:
    """Legacy wrapper for manual triggers."""
    return await generate_ai_reply(db, conversation_id, tenant_id)
