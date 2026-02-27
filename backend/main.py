"""
BrainyWorks – FastAPI Application Entry Point
Mounts all routers, sets up CORS, and manages database lifecycle.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.database import connect_db, close_db
from app.routers import (
    auth, leads, conversations, campaigns, knowledge_base, 
    analytics, calling, subscriptions, webhooks, ai, 
    agents, tenants, v2_orchestrator, v2_reporting,
    v2_conversations, v2_calls
)


import asyncio
from app.automation.followup_engine import run_followup_automation
from app.automation.sequence_engine import run_sequence_engine
from app.services.campaigns.scheduler import campaign_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup + shutdown lifecycle manager."""
    await connect_db()
    
    # Start background automation tasks
    asyncio.create_task(run_followup_automation())
    asyncio.create_task(run_sequence_engine())
    
    # Start AI Brain Campaign Scheduler
    campaign_scheduler.start()
    
    yield
    campaign_scheduler.stop()
    await close_db()


# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-Powered Sales CRM Platform",
    lifespan=lifespan,
)

# CORS: Allow frontend dev server and production domains
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount all routers under /api prefix
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(leads.router, prefix="/api/leads", tags=["Leads"])
app.include_router(conversations.router, prefix="/api/conversations", tags=["Conversations"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI"])
app.include_router(agents.router, prefix="/api/agents", tags=["Agents"])
app.include_router(campaigns.router, prefix="/api/campaigns", tags=["Campaigns"])
app.include_router(knowledge_base.router, prefix="/api/kb", tags=["Knowledge Base"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(calling.router, prefix="/api/calls", tags=["Calling"])
app.include_router(subscriptions.router, prefix="/api/subscriptions", tags=["Subscriptions"])
app.include_router(webhooks.router, prefix="/api/webhooks", tags=["Webhooks"])
app.include_router(tenants.router, prefix="/api/tenants", tags=["Tenants"])

# AI Brain V2 Routers
app.include_router(v2_orchestrator.router, prefix="/api/v2/orchestrator", tags=["Orchestrator V2"])
app.include_router(v2_reporting.router, prefix="/api/v2/reports", tags=["Reporting V2"])
app.include_router(v2_conversations.router, prefix="/api/v2/conversations", tags=["Conversations V2"])
app.include_router(v2_calls.router, prefix="/api/v2/calls", tags=["Calling V2"])


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
