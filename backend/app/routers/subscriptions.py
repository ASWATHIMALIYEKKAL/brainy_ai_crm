"""BrainyWorks – Subscriptions Router: SaaS plan management"""
from fastapi import APIRouter, Depends
from datetime import datetime, timedelta
from app.core.database import get_db
from app.core.dependencies import get_current_user

router = APIRouter()

PLANS = {
    "starter": {
        "name": "Starter",
        "price_inr": 4999,
        "price_usd": 60,
        "features": {
            "max_leads": 500,
            "ai_chatbot": True,
            "ai_calls": 50,
            "campaigns": 5,
            "knowledge_base": True,
            "team_members": 2,
        },
        "description": "Perfect for small teams just getting started",
    },
    "growth": {
        "name": "Growth",
        "price_inr": 12999,
        "price_usd": 156,
        "features": {
            "max_leads": 5000,
            "ai_chatbot": True,
            "ai_calls": 500,
            "campaigns": 50,
            "knowledge_base": True,
            "team_members": 10,
            "advanced_analytics": True,
        },
        "description": "For growing sales teams with automation needs",
    },
    "pro": {
        "name": "Pro",
        "price_inr": 29999,
        "price_usd": 360,
        "features": {
            "max_leads": -1,  # unlimited
            "ai_chatbot": True,
            "ai_calls": -1,
            "campaigns": -1,
            "knowledge_base": True,
            "team_members": -1,
            "advanced_analytics": True,
            "white_label": True,
            "api_access": True,
            "dedicated_support": True,
        },
        "description": "Full-power SaaS for enterprise sales teams",
    },
}


@router.get("/plans")
async def list_plans():
    """List all available subscription plans."""
    return PLANS


@router.get("/current")
async def current_subscription(db=Depends(get_db), current_user=Depends(get_current_user)):
    """Get the current subscription for this tenant."""
    sub = await db.subscriptions.find_one({"tenant_id": current_user["tenant_id"]})
    if not sub:
        return {"plan": "none", "status": "no subscription"}
    return {
        "plan": sub.get("plan"),
        "status": sub.get("status"),
        "price_inr": sub.get("price_inr"),
        "features": sub.get("features", {}),
        "current_period_end": sub.get("current_period_end"),
    }


@router.post("/subscribe")
async def subscribe(plan: str, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Subscribe to a plan (or upgrade). Extend billing period by 30 days."""
    if plan not in PLANS:
        return {"error": f"Unknown plan: {plan}. Choose from: starter, growth, pro"}

    plan_data = PLANS[plan]
    now = datetime.utcnow()

    await db.subscriptions.update_one(
        {"tenant_id": current_user["tenant_id"]},
        {"$set": {
            "plan": plan,
            "price_inr": plan_data["price_inr"],
            "status": "active",
            "features": plan_data["features"],
            "current_period_start": now,
            "current_period_end": now + timedelta(days=30),
        }},
        upsert=True,
    )
    return {"message": f"Subscribed to {plan_data['name']} plan", "plan": plan}
