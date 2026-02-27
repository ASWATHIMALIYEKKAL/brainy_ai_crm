"""BrainyWorks – Leads Router: Full CRUD + AI qualification"""
from fastapi import APIRouter, HTTPException, Depends, Query, BackgroundTasks
from datetime import datetime
from bson import ObjectId
from typing import Optional
from app.models.schemas import LeadCreate, LeadUpdate
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.ai.agents import orchestrator

router = APIRouter()


def serialize_lead(lead: dict) -> dict:
    return {
        "id": str(lead["_id"]),
        "name": lead.get("name", ""),
        "email": lead.get("email"),
        "phone": lead.get("phone"),
        "source": lead.get("source", "manual"),
        "status": lead.get("status", "new"),
        "score": lead.get("score", 0.0),
        "conversion_probability": lead.get("conversion_probability", 0.0),
        "ai_recommendation": lead.get("ai_recommendation", ""),
        "ai_reasoning": lead.get("ai_reasoning", ""),
        "tags": lead.get("tags", []),
        "tenant_id": lead.get("tenant_id", ""),
        "is_hot": lead.get("is_hot", False),
        "assigned_to": str(lead["assigned_to"]) if lead.get("assigned_to") else None,
        "last_contacted": lead.get("last_contacted"),
        "next_followup": lead.get("next_followup"),
        "created_at": lead.get("created_at", datetime.utcnow()),
        "updated_at": lead.get("updated_at", datetime.utcnow()),
    }


@router.get("")
async def list_leads(
    status: Optional[str] = None,
    source: Optional[str] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """List leads with filtering, search, and pagination."""
    tenant_id = current_user["tenant_id"]
    query = {"tenant_id": tenant_id}

    if status:
        query["status"] = status
    if source:
        query["source"] = source
    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"email": {"$regex": search, "$options": "i"}},
            {"phone": {"$regex": search, "$options": "i"}},
        ]

    skip = (page - 1) * page_size
    total = await db.leads.count_documents(query)
    cursor = db.leads.find(query).sort("created_at", -1).skip(skip).limit(page_size)
    leads = await cursor.to_list(length=page_size)

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "leads": [serialize_lead(l) for l in leads],
    }


@router.post("", status_code=201)
async def create_lead(
    lead_in: LeadCreate,
    background_tasks: BackgroundTasks,
    db=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Create a new lead and trigger AI qualification in background."""
    tenant_id = current_user["tenant_id"]
    # Usage metering check
    sub = await db.subscriptions.find_one({"tenant_id": tenant_id})
    if sub:
        max_leads = sub.get("features", {}).get("max_leads", 500)
        if max_leads != -1: # -1 is unlimited
            current_count = await db.leads.count_documents({"tenant_id": tenant_id})
            if current_count >= max_leads:
                raise HTTPException(
                    status_code=403, 
                    detail=f"Lead limit reached ({max_leads}). Please upgrade your plan."
                )

    now = datetime.utcnow()

    doc = {
        "tenant_id": tenant_id,
        "name": lead_in.name,
        "email": lead_in.email,
        "phone": lead_in.phone,
        "source": lead_in.source,
        "status": "new",
        "score": 0.0,
        "conversion_probability": 0.0,
        "tags": lead_in.tags,
        "custom_fields": lead_in.custom_fields,
        "assigned_to": ObjectId(lead_in.assigned_to) if lead_in.assigned_to else None,
        "followup_attempts": 0,
        "flags": {},
        "created_at": now,
        "updated_at": now,
    }
    result = await db.leads.insert_one(doc)
    lead_id = str(result.inserted_id)

    # Trigger AI qualification asynchronously
    background_tasks.add_task(orchestrator.process_new_lead, db, lead_id, tenant_id)

    doc["_id"] = result.inserted_id
    return serialize_lead(doc)


@router.post("/capture", status_code=201)
async def capture_website_lead(
    lead_in: LeadCreate,
    background_tasks: BackgroundTasks,
    db=Depends(get_db),
):
    """
    Public endpoint for website forms to capture leads.
    Requires tenant_id in lead_in (usually passed via API key or hidden field).
    """
    if not lead_in.tenant_id:
        raise HTTPException(status_code=400, detail="tenant_id is required")

    now = datetime.utcnow()
    doc = {
        "tenant_id": lead_in.tenant_id,
        "name": lead_in.name,
        "email": lead_in.email,
        "phone": lead_in.phone,
        "source": "website",
        "status": "new",
        "score": 0.0,
        "conversion_probability": 0.0,
        "tags": lead_in.tags or ["website_form"],
        "custom_fields": lead_in.custom_fields,
        "followup_attempts": 0,
        "flags": {},
        "created_at": now,
        "updated_at": now,
    }
    result = await db.leads.insert_one(doc)
    lead_id = str(result.inserted_id)

    background_tasks.add_task(orchestrator.process_new_lead, db, lead_id, lead_in.tenant_id)
    
    return {"status": "success", "lead_id": lead_id}


@router.get("/{lead_id}")
async def get_lead(lead_id: str, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Get a single lead by ID."""
    lead = await db.leads.find_one({"_id": ObjectId(lead_id), "tenant_id": current_user["tenant_id"]})
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return serialize_lead(lead)


@router.put("/{lead_id}")
async def update_lead(lead_id: str, lead_in: LeadUpdate, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Update lead fields."""
    update_data = {k: v for k, v in lead_in.dict().items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()

    result = await db.leads.update_one(
        {"_id": ObjectId(lead_id), "tenant_id": current_user["tenant_id"]},
        {"$set": update_data}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Lead not found")

    updated = await db.leads.find_one({"_id": ObjectId(lead_id)})
    return serialize_lead(updated)


@router.delete("/{lead_id}", status_code=204)
async def delete_lead(lead_id: str, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Delete a lead."""
    result = await db.leads.delete_one({"_id": ObjectId(lead_id), "tenant_id": current_user["tenant_id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Lead not found")


@router.post("/{lead_id}/qualify")
async def re_qualify_lead(lead_id: str, background_tasks: BackgroundTasks, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Manually trigger AI re-qualification of a lead."""
    from app.ai.agents.qualification_agent import qualify_lead
    result = await qualify_lead(db, lead_id, current_user["tenant_id"])
    return {"message": "Qualification complete", "result": result}


@router.get("/{lead_id}/timeline")
async def get_lead_timeline(lead_id: str, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Get full activity timeline for a lead: messages, calls, agent actions."""
    lead = await db.leads.find_one({"_id": ObjectId(lead_id), "tenant_id": current_user["tenant_id"]})
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    # Conversations
    convs = await db.conversations.find({"lead_id": ObjectId(lead_id)}).to_list(20)

    # Call logs
    calls = await db.call_logs.find({"lead_id": ObjectId(lead_id)}).to_list(20)

    # Agent actions
    actions = await db.agent_actions.find({"lead_id": ObjectId(lead_id)}).to_list(20)

    timeline = []
    for c in convs:
        timeline.append({"type": "conversation", "channel": c.get("channel"), "date": c.get("created_at"), "id": str(c["_id"])})
    for c in calls:
        timeline.append({"type": "call", "status": c.get("status"), "duration": c.get("duration_seconds"), "date": c.get("created_at")})
    for a in actions:
        timeline.append({"type": "agent_action", "agent": a.get("agent_type"), "action": a.get("action"), "date": a.get("created_at")})

    timeline.sort(key=lambda x: x.get("date") or datetime.utcnow(), reverse=True)
    return {"lead": serialize_lead(lead), "timeline": timeline}
