"""
BrainyWorks – Database Layer
Async MongoDB connection using Motor driver.
Initializes all collections and creates indexes on startup.
"""

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import IndexModel, ASCENDING, DESCENDING
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Global database client
client: AsyncIOMotorClient = None
db = None


async def connect_db():
    """Connect to MongoDB on application startup."""
    global client, db
    logger.info(f"Connecting to MongoDB at {settings.MONGODB_URL}")
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB_NAME]
    await create_indexes()
    logger.info("MongoDB connected and indexes ensured.")


async def close_db():
    """Close MongoDB connection on application shutdown."""
    global client
    if client:
        client.close()
        logger.info("MongoDB connection closed.")


def get_db():
    """Return active database instance (used as dependency)."""
    return db


async def create_indexes():
    """Create all required indexes for performance and uniqueness."""
    # Users: unique email, tenant lookup
    await db.users.create_indexes([
        IndexModel([("email", ASCENDING)], unique=True),
        IndexModel([("tenant_id", ASCENDING)]),
    ])

    # Leads: multi-field queries for CRM filtering
    await db.leads.create_indexes([
        IndexModel([("tenant_id", ASCENDING)]),
        IndexModel([("tenant_id", ASCENDING), ("status", ASCENDING)]),
        IndexModel([("tenant_id", ASCENDING), ("score", DESCENDING)]),
        IndexModel([("tenant_id", ASCENDING), ("source", ASCENDING)]),
        IndexModel([("assigned_to", ASCENDING)]),
        IndexModel([("next_followup", ASCENDING)]),
    ])

    # Conversations
    await db.conversations.create_indexes([
        IndexModel([("tenant_id", ASCENDING)]),
        IndexModel([("lead_id", ASCENDING)]),
        IndexModel([("status", ASCENDING)]),
    ])

    # Messages: always fetched by conversation + time
    await db.messages.create_indexes([
        IndexModel([("conversation_id", ASCENDING), ("created_at", ASCENDING)]),
    ])

    # CallLogs
    await db.call_logs.create_indexes([
        IndexModel([("tenant_id", ASCENDING)]),
        IndexModel([("lead_id", ASCENDING)]),
    ])

    # Campaigns
    await db.campaigns.create_indexes([
        IndexModel([("tenant_id", ASCENDING)]),
        IndexModel([("status", ASCENDING)]),
    ])

    # Agent Actions: audit trail
    await db.agent_actions.create_indexes([
        IndexModel([("tenant_id", ASCENDING)]),
        IndexModel([("lead_id", ASCENDING)]),
        IndexModel([("agent_type", ASCENDING)]),
    ])

    # Analytics snapshots
    await db.analytics_snapshots.create_indexes([
        IndexModel([("tenant_id", ASCENDING), ("period", ASCENDING), ("date", DESCENDING)]),
    ])

    # Knowledge Base Docs
    await db.knowledge_base_docs.create_indexes([
        IndexModel([("tenant_id", ASCENDING)]),
        IndexModel([("doc_type", ASCENDING)]),
    ])

    # Embeddings: used for cosine similarity search
    await db.embeddings.create_indexes([
        IndexModel([("doc_id", ASCENDING)]),
    ])

    # Subscriptions
    await db.subscriptions.create_indexes([
        IndexModel([("tenant_id", ASCENDING)], unique=True),
    ])

    # Audit Logs: 90-day TTL retention
    await db.audit_logs.create_indexes([
        IndexModel([("tenant_id", ASCENDING)]),
        IndexModel([("timestamp", ASCENDING)], expireAfterSeconds=60 * 60 * 24 * 90),
    ])

    logger.info("All MongoDB indexes created/verified.")
