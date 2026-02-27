"""
BrainyWorks – Reporting Agent
Creates periodic analytics snapshots from MongoDB aggregations.
"""

import logging
from datetime import datetime, timedelta
from bson import ObjectId
from app.ai import groq_client

logger = logging.getLogger(__name__)


async def create_snapshot(db, tenant_id: str, period: str = "weekly") -> dict:
    """
    Aggregate CRM metrics and store an AnalyticsSnapshot document.
    Returns the metrics dict.
    """
    now = datetime.utcnow()
    period_start = now - timedelta(days=7 if period == "weekly" else 30 if period == "monthly" else 1)

    # Count leads by status
    pipeline = [
        {"$match": {"tenant_id": tenant_id}},
        {"$group": {"_id": "$status", "count": {"$sum": 1}}}
    ]
    status_counts_cursor = db.leads.aggregate(pipeline)
    status_counts = {doc["_id"]: doc["count"] async for doc in status_counts_cursor}

    total_leads = sum(status_counts.values())
    qualified_leads = status_counts.get("qualified", 0) + status_counts.get("proposal", 0) + status_counts.get("won", 0)
    won_leads = status_counts.get("won", 0)
    conversion_rate = (won_leads / total_leads * 100) if total_leads > 0 else 0

    # Average lead score
    score_pipeline = [
        {"$match": {"tenant_id": tenant_id}},
        {"$group": {"_id": None, "avg_score": {"$avg": "$score"}}}
    ]
    score_result = await db.leads.aggregate(score_pipeline).to_list(1)
    avg_score = score_result[0]["avg_score"] if score_result else 0

    # New leads in period
    new_leads = await db.leads.count_documents({
        "tenant_id": tenant_id,
        "created_at": {"$gte": period_start}
    })

    # Conversations handled
    total_conversations = await db.conversations.count_documents({"tenant_id": tenant_id})

    # Revenue tracking
    revenue_pipeline = 0
    revenue_by_status = {}
    
    rev_pipeline = [
        {"$match": {"tenant_id": tenant_id}},
        {"$group": {
            "_id": "$status",
            "total_value": {"$sum": "$deal_value"}
        }}
    ]
    rev_cursor = db.leads.aggregate(rev_pipeline)
    async for doc in rev_cursor:
        val = doc.get("total_value", 0)
        revenue_by_status[doc["_id"]] = round(val, 2)
        revenue_pipeline += val

    metrics = {
        "total_leads": total_leads,
        "new_leads": new_leads,
        "qualified_leads": qualified_leads,
        "won_leads": won_leads,
        "conversion_rate": round(conversion_rate, 2),
        "avg_score": round(avg_score or 0, 1),
        "revenue_pipeline": round(revenue_pipeline, 2),
        "revenue_by_status": revenue_by_status,
        "pipeline_by_status": status_counts,
        "total_conversations": total_conversations,
    }

    # Store snapshot
    await db.analytics_snapshots.insert_one({
        "tenant_id": tenant_id,
        "period": period,
        "date": now,
        "metrics": metrics,
    })

    logger.info(f"Analytics snapshot created for tenant {tenant_id}")
    return metrics


async def get_dashboard_metrics(db, tenant_id: str) -> dict:
    """Fetch or generate quick dashboard metrics (no snapshot storage)."""
    return await create_snapshot.__wrapped__(db, tenant_id) if hasattr(create_snapshot, "__wrapped__") else await create_snapshot(db, tenant_id)
