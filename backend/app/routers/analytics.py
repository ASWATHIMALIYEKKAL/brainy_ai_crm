"""BrainyWorks – Analytics Router: Dashboard metrics, pipeline, reports, AI insights"""
from fastapi import APIRouter, Depends
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.ai.agents.reporting_agent import create_snapshot
from app.ai.agents.insight_agent import generate_insights, get_latest_insights

router = APIRouter()


@router.get("/dashboard")
async def dashboard_stats(db=Depends(get_db), current_user=Depends(get_current_user)):
    """Main dashboard: KPI metrics + Churn + Health."""
    tenant_id = current_user["tenant_id"]
    metrics = await create_snapshot(db, tenant_id, period="daily")
    
    # Add real-time intelligence
    from app.ai.intelligence_service import calculate_pipeline_health, detect_churn
    metrics["pipeline_health"] = await calculate_pipeline_health(db, tenant_id)
    metrics["churn_risks"] = await detect_churn(db, tenant_id)
    
    return metrics


@router.get("/pipeline")
async def pipeline_breakdown(db=Depends(get_db), current_user=Depends(get_current_user)):
    """Pipeline breakdown by status with counts and percentages."""
    tenant_id = current_user["tenant_id"]
    pipeline = [
        {"$match": {"tenant_id": tenant_id}},
        {"$group": {"_id": "$status", "count": {"$sum": 1}, "avg_score": {"$avg": "$score"}}},
        {"$sort": {"count": -1}}
    ]
    results = await db.leads.aggregate(pipeline).to_list(10)
    total = sum(r["count"] for r in results)
    return {
        "total": total,
        "stages": [
            {
                "status": r["_id"],
                "count": r["count"],
                "percentage": round(r["count"] / total * 100, 1) if total > 0 else 0,
                "avg_score": round(r.get("avg_score") or 0, 1),
            }
            for r in results
        ],
    }


@router.get("/reports")
async def generate_report(db=Depends(get_db), current_user=Depends(get_current_user)):
    """Generate a full weekly report with AI insights."""
    tenant_id = current_user["tenant_id"]
    snapshot = await create_snapshot(db, tenant_id, period="weekly")
    insights = await generate_insights(db, tenant_id, snapshot)
    return {"metrics": snapshot, "ai_insights": insights}


@router.get("/insights")
async def get_insights(db=Depends(get_db), current_user=Depends(get_current_user)):
    """Get the most recent AI-generated insights for this tenant."""
    insights = await get_latest_insights(db, current_user["tenant_id"])
    return {"insights": insights}
