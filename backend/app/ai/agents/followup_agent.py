"""
BrainyWorks – Follow-up Agent
Sends automated follow-up messages via email with exponential backoff.
"""

import logging
from datetime import datetime, timedelta
from bson import ObjectId
from app.ai import groq_client

logger = logging.getLogger(__name__)

# Follow-up delay schedule: attempt 1 → 1day, 2 → 3days, 3 → 7days
FOLLOWUP_DELAYS = {1: 1, 2: 3, 3: 7}


async def schedule_followup(db, lead_id: str, tenant_id: str, attempt: int):
    """Schedule a follow-up for a lead at the appropriate delay."""
    delay_days = FOLLOWUP_DELAYS.get(attempt, 7)
    next_followup = datetime.utcnow() + timedelta(days=delay_days)

    await db.leads.update_one(
        {"_id": ObjectId(lead_id)},
        {"$set": {
            "next_followup": next_followup,
            "followup_attempts": attempt,
        }}
    )
    logger.info(f"Follow-up attempt {attempt} scheduled for lead {lead_id} at {next_followup}")


async def send_followup(db, lead_id: str, tenant_id: str, attempt: int):
    """
    Generate and 'send' a personalized follow-up message.
    In production: integrate email/WhatsApp service here.
    """
    lead = await db.leads.find_one({"_id": ObjectId(lead_id)})
    if not lead:
        return

    message = await groq_client.generate_followup_message(lead, attempt)

    # Log the follow-up action
    await db.agent_actions.insert_one({
        "tenant_id": tenant_id,
        "agent_type": "followup",
        "lead_id": ObjectId(lead_id),
        "action": "send_followup",
        "input": {"attempt": attempt},
        "output": {"message": message},
        "status": "completed",
        "created_at": datetime.utcnow(),
    })

    # Update lead's last_contacted + schedule next
    await db.leads.update_one(
        {"_id": ObjectId(lead_id)},
        {"$set": {
            "last_contacted": datetime.utcnow(),
            "followup_attempts": attempt,
        }}
    )

    await schedule_followup(db, lead_id, tenant_id, attempt + 1)
    logger.info(f"Follow-up attempt {attempt} sent to lead {lead_id}")
    return message
