"""BrainyWorks – Calling Router: Initiate AI calls and manage call logs"""
from fastapi import APIRouter, HTTPException, Depends
from bson import ObjectId
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.ai.agents.calling_agent import initiate_call, process_call_transcript

router = APIRouter()


@router.post("/initiate")
async def start_call(lead_id: str, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Initiate an AI-powered outbound call script generation."""
    from app.services.calling.calling_agent import calling_agent
    script = await calling_agent.get_script(lead_id)
    return {"status": "script_generated", "script": script}


@router.post("/analyze")
async def analyze_call(
    lead_id: str, 
    transcript: str, 
    db=Depends(get_db), 
    current_user=Depends(get_current_user)
):
    """Analyze a call transcript and update lead data."""
    from app.services.calling.calling_agent import calling_agent
    result = await calling_agent.process_transcript(
        lead_id=lead_id,
        transcript=transcript,
        tenant_id=current_user["tenant_id"]
    )
    return result


@router.post("/twiml")
async def get_twiml():
    """TwiML for AI call flow using Twilio Gather."""
    # This is a simplified version. In a full implementation, you'd use 
    # Twilio <Gather> to stream speech to your AI or use a dedicated AI voice service.
    from twilio.twiml.voice_response import VoiceResponse
    resp = VoiceResponse()
    resp.say("Hello! This is an AI assistant from BrainyWorks. How can I help you today?")
    resp.gather(input="speech", action="/api/webhooks/twilio", timeout=5)
    return str(resp)

@router.get("/{log_id}")
async def get_call_log(log_id: str, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Get a call log by ID."""
    log = await db.call_logs.find_one({"_id": ObjectId(log_id), "tenant_id": current_user["tenant_id"]})
    if not log:
        raise HTTPException(status_code=404, detail="Call log not found")
    return {
        "id": str(log["_id"]),
        "lead_id": str(log["lead_id"]),
        "call_sid": log.get("call_sid"),
        "direction": log.get("direction"),
        "status": log.get("status"),
        "duration_seconds": log.get("duration_seconds", 0),
        "transcript": log.get("transcript", ""),
        "sentiment_score": log.get("sentiment_score", 0.0),
        "ai_summary": log.get("ai_summary", ""),
        "created_at": log.get("created_at"),
    }


@router.get("")
async def list_calls(db=Depends(get_db), current_user=Depends(get_current_user)):
    """List all call logs for this tenant."""
    calls = await db.call_logs.find({"tenant_id": current_user["tenant_id"]}).sort("created_at", -1).to_list(50)
    return [{"id": str(c["_id"]), **{k: v for k, v in c.items() if k != "_id"}} for c in calls]
