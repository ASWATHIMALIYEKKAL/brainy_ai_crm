"""BrainyWorks – Webhooks Router: WhatsApp, Meta Ads, Twilio event handlers"""
import logging
from fastapi import APIRouter, Request, HTTPException, Depends, BackgroundTasks
from datetime import datetime
from bson import ObjectId

logger = logging.getLogger(__name__)
from app.core.database import get_db
from app.core.config import settings
from app.ai.agents.orchestrator import process_new_lead
from app.ai.agents.chatbot_agent import reply_to_message
from app.ai.agents.calling_agent import process_call_transcript

router = APIRouter()


@router.get("/{tenant_id}/whatsapp")
async def whatsapp_verify(tenant_id: str, request: Request):
    """WhatsApp webhook verification handshake."""
    params = dict(request.query_params)
    if params.get("hub.verify_token") == settings.WHATSAPP_VERIFY_TOKEN:
        return int(params.get("hub.challenge", 0))
    raise HTTPException(status_code=403, detail="Verification failed")


@router.post("/{tenant_id}/whatsapp")
async def whatsapp_webhook(tenant_id: str, request: Request, background_tasks: BackgroundTasks, db=Depends(get_db)):
    """Handle incoming WhatsApp messages → create lead or reply to existing."""
    body = await request.json()
    try:
        entry = body["entry"][0]["changes"][0]["value"]
        messages = entry.get("messages", [])

        for msg in messages:
            sender_phone = msg.get("from")
            text = msg.get("text", {}).get("body", "")

            # Find or create lead
            lead = await db.leads.find_one({"phone": sender_phone, "tenant_id": tenant_id})
            if not lead:
                result = await db.leads.insert_one({
                    "tenant_id": tenant_id,
                    "name": entry.get("contacts", [{}])[0].get("profile", {}).get("name", sender_phone),
                    "phone": sender_phone,
                    "source": "whatsapp",
                    "status": "new",
                    "score": 0.0,
                    "conversion_probability": 0.0,
                    "tags": [],
                    "custom_fields": {},
                    "followup_attempts": 0,
                    "flags": {},
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow(),
                })
                lead_id = str(result.inserted_id)
                # Qualify in background
                background_tasks.add_task(process_new_lead, db, lead_id, tenant_id)
            else:
                lead_id = str(lead["_id"])

            # Find or create conversation
            conv = await db.conversations.find_one({
                "lead_id": ObjectId(lead_id),
                "tenant_id": tenant_id,
                "channel": "whatsapp",
                "status": "open"
            })
            if not conv:
                conv_result = await db.conversations.insert_one({
                    "tenant_id": tenant_id,
                    "lead_id": ObjectId(lead_id),
                    "channel": "whatsapp",
                    "status": "open",
                    "ai_handled": True,
                    "sentiment_score": 0.0,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow(),
                })
                conv_id = str(conv_result.inserted_id)
            else:
                conv_id = str(conv["_id"])

            # Store lead's message
            if text:
                await db.messages.insert_one({
                    "conversation_id": ObjectId(conv_id),
                    "lead_id": ObjectId(lead_id),
                    "sender": "lead",
                    "content": text,
                    "message_type": "text",
                    "metadata": {},
                    "created_at": datetime.utcnow(),
                })

                # Update conversation
                await db.conversations.update_one(
                    {"_id": ObjectId(conv_id)},
                    {"$set": {"updated_at": datetime.utcnow()}}
                )

                # AI reply (in background to avoid webhook timeout)
                background_tasks.add_task(reply_to_message, db, conv_id, text, tenant_id)

    except (KeyError, IndexError):
        pass  # Silently ignore malformed payloads

    return {"status": "ok"}


@router.post("/{tenant_id}/meta-ads")
async def meta_ads_webhook(tenant_id: str, request: Request, background_tasks: BackgroundTasks, db=Depends(get_db)):
    """Handle Meta Lead Ads form submissions."""
    body = await request.json()
    try:
        for entry in body.get("entry", []):
            for change in entry.get("changes", []):
                lead_data = change.get("value", {})
                field_data = lead_data.get("field_data", [])
                fields = {f["name"]: f.get("values", [""])[0] for f in field_data}

                result = await db.leads.insert_one({
                    "tenant_id": tenant_id,
                    "name": f"{fields.get('first_name', '')} {fields.get('last_name', '')}".strip(),
                    "email": fields.get("email", ""),
                    "phone": fields.get("phone_number", ""),
                    "source": "meta_ads",
                    "status": "new",
                    "score": 0.0,
                    "conversion_probability": 0.0,
                    "tags": ["meta_ad"],
                    "custom_fields": fields,
                    "followup_attempts": 0,
                    "flags": {},
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow(),
                })
                background_tasks.add_task(process_new_lead, db, str(result.inserted_id), tenant_id)
    except Exception:
        pass

    return {"status": "ok"}


@router.post("/{tenant_id}/google-ads")
async def google_ads_webhook(tenant_id: str, request: Request, background_tasks: BackgroundTasks, db=Depends(get_db)):
    """Handle Google Ads Lead Form submissions."""
    # Google Ads validation (simple token check)
    params = dict(request.query_params)
    if params.get("google_key") != settings.GOOGLE_ADS_VERIFY_TOKEN:
        raise HTTPException(status_code=403, detail="Invalid Google Ads token")

    body = await request.json()
    try:
        # Google Ads lead form format
        email = body.get("email", "")
        phone = body.get("phone_number", "")
        name = body.get("full_name", "Google Lead")
        
        result = await db.leads.insert_one({
            "tenant_id": tenant_id,
            "name": name,
            "email": email,
            "phone": phone,
            "source": "google_ads",
            "status": "new",
            "score": 0.0,
            "conversion_probability": 0.0,
            "tags": ["google_ad"],
            "custom_fields": body,
            "followup_attempts": 0,
            "flags": {},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        })
        background_tasks.add_task(process_new_lead, db, str(result.inserted_id), tenant_id)
    except Exception as e:
        logger.error(f"Google Ads webhook error: {e}")

    return {"status": "ok"}


@router.post("/{tenant_id}/twilio")
async def twilio_webhook(tenant_id: str, request: Request, db=Depends(get_db)):
    """Handle Twilio call status callbacks and process transcripts."""
    form_data = await request.form()
    call_sid = form_data.get("CallSid", "")
    call_status = form_data.get("CallStatus", "")
    transcript = form_data.get("SpeechResult", "")  # from Twilio Gather

    if call_sid:
        update_data = {"status": call_status}
        if form_data.get("CallDuration"):
            update_data["duration_seconds"] = int(form_data.get("CallDuration", 0))

        await db.call_logs.update_one(
            {"call_sid": call_sid, "tenant_id": tenant_id},
            {"$set": update_data}
        )

        if transcript and call_status == "completed":
            log = await db.call_logs.find_one({"call_sid": call_sid, "tenant_id": tenant_id})
            if log:
                await process_call_transcript(db, str(log["_id"]), transcript)

    return {"status": "received"}
