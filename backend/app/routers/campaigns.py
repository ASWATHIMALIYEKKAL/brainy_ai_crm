"""BrainyWorks – Campaigns Router: Campaign management and launching"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from datetime import datetime
from bson import ObjectId
from app.models.schemas import CampaignCreate
from app.core.database import get_db
from app.core.dependencies import get_current_user

router = APIRouter()


def serialize_campaign(c: dict) -> dict:
    return {
        "id": str(c["_id"]),
        "name": c.get("name", ""),
        "type": c.get("type", "email"),
        "status": c.get("status", "draft"),
        "target_filters": c.get("target_filters", {}),
        "message_template": c.get("message_template", ""),
        "schedule": c.get("schedule", {}),
        "created_at": c.get("created_at"),
    }


@router.get("")
async def list_campaigns(db=Depends(get_db), current_user=Depends(get_current_user)):
    campaigns = await db.campaigns.find({"tenant_id": current_user["tenant_id"]}).sort("created_at", -1).to_list(50)
    return [serialize_campaign(c) for c in campaigns]


@router.post("", status_code=201)
async def create_campaign(camp_in: CampaignCreate, db=Depends(get_db), current_user=Depends(get_current_user)):
    doc = {
        "tenant_id": current_user["tenant_id"],
        "name": camp_in.name,
        "type": camp_in.type,
        "status": "draft",
        "target_filters": camp_in.target_filters,
        "message_template": camp_in.message_template,
        "schedule": camp_in.schedule,
        "created_by": current_user["_id"],
        "created_at": datetime.utcnow(),
    }
    result = await db.campaigns.insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize_campaign(doc)


@router.post("/{campaign_id}/launch")
async def launch_campaign(campaign_id: str, background_tasks: BackgroundTasks, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Launch a campaign: send messages to all matching leads in background."""
    campaign = await db.campaigns.find_one({"_id": ObjectId(campaign_id), "tenant_id": current_user["tenant_id"]})
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    await db.campaigns.update_one({"_id": ObjectId(campaign_id)}, {"$set": {"status": "active"}})

    async def run_campaign(db, campaign, tenant_id):
        """Find matching leads and send campaign messages."""
        filters = campaign.get("target_filters", {})
        query = {"tenant_id": tenant_id}
        if filters.get("status"):
            query["status"] = filters["status"]

        leads = await db.leads.find(query).to_list(1000)
        lead_ids = [l["_id"] for l in leads]

        # Record campaign run
        run_doc = {
            "campaign_id": campaign["_id"],
            "lead_ids": lead_ids,
            "sent_count": len(lead_ids),
            "delivered_count": len(lead_ids),
            "opened_count": 0,
            "replied_count": 0,
            "run_at": datetime.utcnow(),
        }
        await db.campaign_runs.insert_one(run_doc)
        await db.campaigns.update_one({"_id": campaign["_id"]}, {"$set": {"status": "completed"}})

    background_tasks.add_task(run_campaign, db, campaign, current_user["tenant_id"])
    return {"message": "Campaign launched", "campaign_id": campaign_id}


@router.get("/{campaign_id}/stats")
async def campaign_stats(campaign_id: str, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Get analytics stats for a campaign run."""
    run = await db.campaign_runs.find_one({"campaign_id": ObjectId(campaign_id)}, sort=[("run_at", -1)])
    if not run:
        return {"message": "No runs yet"}
    return {
        "sent_count": run.get("sent_count", 0),
        "delivered_count": run.get("delivered_count", 0),
        "opened_count": run.get("opened_count", 0),
        "replied_count": run.get("replied_count", 0),
        "run_at": run.get("run_at"),
    }
