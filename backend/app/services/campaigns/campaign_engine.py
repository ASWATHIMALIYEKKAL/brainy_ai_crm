"""
BrainyWorks – Campaign Automation Engine
Processes automation cycles for active campaigns.
"""

import logging
from datetime import datetime
from typing import List, Dict, Any
from app.core.database import get_db
from app.services.campaigns.rule_evaluator import rule_evaluator
from app.services.orchestrator.orchestrator import orchestrator

logger = logging.getLogger(__name__)

class CampaignEngine:
    def __init__(self):
        self.db = get_db()

    async def run_automation_cycle(self):
        """
        Main background process: Iterate through campaigns -> leads -> rules -> act.
        """
        logger.info("Starting Campaign Automation Cycle...")
        try:
            # 1. Fetch Active Campaigns
            campaigns = await self.db.campaigns.find({"status": "active"}).to_list(100)
            
            for campaign in campaigns:
                tenant_id = campaign.get("tenant_id")
                
                # 2. Fetch Leads for this Tenant
                leads = await self.db.leads.find({"tenant_id": tenant_id}).to_list(1000)
                
                for lead in leads:
                    # 3. Evaluate Rule
                    if rule_evaluator.evaluate(lead, campaign):
                        # 4. Trigger Action via Orchestrator
                        await orchestrator.handle_event(
                            event_type="campaign_triggered",
                            lead_id=str(lead["_id"]),
                            tenant_id=tenant_id,
                            metadata={"campaign_id": str(campaign["_id"])}
                        )
                        
                        # 5. Log Campaign Run
                        await self.db.campaign_runs.insert_one({
                            "campaign_id": campaign["_id"],
                            "lead_id": lead["_id"],
                            "tenant_id": tenant_id,
                            "timestamp": datetime.utcnow(),
                            "status": "triggered"
                        })
                        
            logger.info("Campaign Automation Cycle Completed.")

        except Exception as e:
            logger.error(f"Campaign Engine Error: {e}")

# Singleton instance
campaign_engine = CampaignEngine()
