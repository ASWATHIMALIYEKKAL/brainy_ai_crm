"""
BrainyWorks – Calling Agent
Initiates AI-powered calls via Twilio and analyzes call transcripts.
"""

import logging
from datetime import datetime
from bson import ObjectId
from app.core.config import settings
from app.ai import groq_client

logger = logging.getLogger(__name__)


async def initiate_call(db, lead_id: str, tenant_id: str) -> dict:
    """
    Initiate an AI-powered outbound call to a lead using Twilio.
    Stores the call log and returns the call SID.
    """
    lead = await db.leads.find_one({"_id": ObjectId(lead_id)})
    if not lead:
        return {"error": "Lead not found"}

    phone = lead.get("phone")
    if not phone:
        return {"error": "Lead has no phone number"}

    # Check for Twilio Credentials
    is_simulated = False
    if not settings.TWILIO_ACCOUNT_SID or "your_sid" in settings.TWILIO_ACCOUNT_SID:
        is_simulated = True
        call_sid = f"SIM_{lead_id[:8]}"
        logger.warning(f"Twilio SID not configured – simulating call to {phone}")
    else:
        # Make Twilio API call
        try:
            from twilio.rest import Client
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)

            # In a real app, this would be a public URL for Twiml
            # For local dev simulation, we'll let it fail or log it
            call = client.calls.create(
                to=phone,
                from_=settings.TWILIO_PHONE_NUMBER,
                url="http://demo.twilio.com/docs/classic.mp3", # Fallback for demo
            )
            call_sid = call.sid
        except ImportError:
            is_simulated = True
            call_sid = f"SIM_{lead_id[:8]}"
            logger.warning("Twilio package not installed – simulating call")
        except Exception as e:
            logger.error(f"Twilio call failed: {e}")
            is_simulated = True
            call_sid = f"ERR_{lead_id[:8]}"

    # Log the call
    log_result = await db.call_logs.insert_one({
        "tenant_id": tenant_id,
        "lead_id": ObjectId(lead_id),
        "call_sid": call_sid,
        "direction": "outbound",
        "status": "initiated",
        "is_simulated": is_simulated,
        "duration_seconds": 0,
        "transcript": "Simulation: Lead discussed pricing and interest was high." if is_simulated else "",
        "sentiment_score": 0.8 if is_simulated else 0.0,
        "recording_url": "",
        "ai_summary": "Simulated call for demo purposes." if is_simulated else "",
        "created_at": datetime.utcnow(),
    })

    logger.info(f"Call initiated for lead {lead_id}, SID: {call_sid} (Simulated: {is_simulated})")
    return {
        "call_sid": call_sid, 
        "log_id": str(log_result.inserted_id),
        "is_simulated": is_simulated
    }


async def process_call_transcript(db, call_log_id: str, transcript: str):
    """
    After a call completes, analyze the transcript:
    - Compute sentiment score
    - Generate AI summary
    - Update call log and lead status
    """
    sentiment = await groq_client.analyze_sentiment(transcript)

    summary_prompt = f"""Summarize this sales call transcript in 3 bullet points:
Key points discussed, lead interest level, and agreed next steps.

Transcript:
{transcript}

Respond with bullet points only."""

    ai_summary = await groq_client.chat_complete(
        messages=[{"role": "user", "content": summary_prompt}],
        temperature=0.3,
        max_tokens=200,
    )

    await db.call_logs.update_one(
        {"_id": ObjectId(call_log_id)},
        {"$set": {
            "transcript": transcript,
            "sentiment_score": sentiment,
            "ai_summary": ai_summary,
            "status": "completed",
        }}
    )

    logger.info(f"Call transcript processed for log {call_log_id}")
    return {"sentiment": sentiment, "summary": ai_summary}
