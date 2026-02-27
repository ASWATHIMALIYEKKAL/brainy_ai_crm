"""
BrainyWorks – Insight Agent
Generates executive-level AI insights from analytics snapshots.
"""

import logging
from datetime import datetime
from app.ai import groq_client

logger = logging.getLogger(__name__)


async def generate_insights(db, tenant_id: str, metrics: dict) -> str:
    """
    Generate actionable AI insights from CRM metrics.
    Returns a markdown-formatted insights text string.
    """
    insights = await groq_client.generate_insight(metrics)

    # Store insight in analytics snapshot (append to latest)
    await db.analytics_snapshots.update_one(
        {"tenant_id": tenant_id},
        {"$set": {"ai_insights": insights, "insights_generated_at": datetime.utcnow()}},
        sort=[("date", -1)],
    )

    logger.info(f"Insights generated for tenant {tenant_id}")
    return insights


async def get_latest_insights(db, tenant_id: str) -> str:
    """Retrieve the most recent AI insights for a tenant."""
    snapshot = await db.analytics_snapshots.find_one(
        {"tenant_id": tenant_id, "ai_insights": {"$exists": True}},
        sort=[("date", -1)],
    )
    if snapshot:
        return snapshot.get("ai_insights", "No insights available yet.")
    return "No insights available. Run the weekly report to generate insights."
