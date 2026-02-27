"""
BrainyWorks – Campaign Scheduler
Managed periodic tasks using APScheduler.
"""

import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.services.campaigns.campaign_engine import campaign_engine

logger = logging.getLogger(__name__)

class CampaignScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()

    def start(self):
        """Register and start all background jobs."""
        if not self.scheduler.running:
            # Run automation cycle every hour
            self.scheduler.add_job(
                campaign_engine.run_automation_cycle, 
                "interval", 
                hours=1,
                id="campaign_automation_job"
            )
            self.scheduler.start()
            logger.info("APScheduler: Campaign Automation Job Started (1h interval).")

    def stop(self):
        self.scheduler.shutdown()
        logger.info("APScheduler: Stopped.")

# Singleton instance
campaign_scheduler = CampaignScheduler()
