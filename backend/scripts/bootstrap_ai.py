import asyncio
import os
from datetime import datetime
from bson import ObjectId
import motor.motor_asyncio
from dotenv import load_dotenv

# Add the backend directory to sys.path to import app modules
import sys
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.ai.rag_service import index_document

load_dotenv(dotenv_path='backend/.env')

async def bootstrap():
    url = os.getenv("MONGODB_URL")
    db_name = os.getenv("MONGODB_DB_NAME", "brainyworks")
    print(f"Connecting to MongoDB at {url}...")
    client = motor.motor_asyncio.AsyncIOMotorClient(url)
    db = client[db_name]

    # 1. Ensure we have a tenant (default one from seed or first user)
    # For dev, we'll use a fixed tenant_id or create one
    tenant_id = "default_tenant"
    
    # 2. Create a sample Lead
    print("Creating sample lead...")
    lead_doc = {
        "tenant_id": tenant_id,
        "name": "John Beta",
        "email": "john.beta@example.com",
        "phone": "+15550001111",
        "source": "manual",
        "status": "new",
        "score": 65.0,
        "conversion_probability": 0.4,
        "tags": ["beta_tester"],
        "custom_fields": {"company": "BetaCorp"},
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    lead_result = await db.leads.insert_one(lead_doc)
    lead_id = lead_result.inserted_id
    print(f"Lead created with ID: {lead_id}")

    # 3. Create a Knowledge Base Document
    print("Creating sample KB document...")
    kb_content = """
    BrainyWorks is an AI-powered CRM that automates sales.
    Pricing: Starter is ₹4,999/month, Growth is ₹12,999/month, Pro is ₹29,999/month.
    Features: Lead capture, AI Chatbot, AI Calling Agent, Campaign automation.
    The AI Chatbot uses RAG to answer customer questions accurately.
    Our office is located in Bangalore, India.
    """
    kb_doc = {
        "tenant_id": tenant_id,
        "title": "BrainyWorks Product Guide",
        "content": kb_content,
        "doc_type": "product",
        "created_at": datetime.utcnow(),
    }
    kb_result = await db.knowledge_base_docs.insert_one(kb_doc)
    kb_id = str(kb_result.inserted_id)
    print(f"KB document created with ID: {kb_id}")

    # 4. Index for RAG
    print("Indexing KB document for RAG...")
    # Mocking db object to match rag_service expectations if needed, but db is already motor client
    chunks = await index_document(db, kb_id, kb_content, tenant_id)
    print(f"Indexed {chunks} chunks.")

    # 5. Create a Conversation
    print("Creating sample conversation...")
    conv_doc = {
        "tenant_id": tenant_id,
        "lead_id": lead_id,
        "channel": "website_chat",
        "status": "open",
        "ai_handled": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    conv_result = await db.conversations.insert_one(conv_doc)
    conv_id = conv_result.inserted_id
    print(f"Conversation created with ID: {conv_id}")

    # 6. Add a first message from Lead
    print("Adding initial lead message...")
    await db.messages.insert_one({
        "conversation_id": conv_id,
        "lead_id": lead_id,
        "sender": "lead",
        "content": "Hi, how much does the Starter plan cost?",
        "message_type": "text",
        "created_at": datetime.utcnow(),
    })
    
    print("\nBootstrap complete! You can now log in and see the 'John Beta' conversation.")
    print("The system now has data for the AI to process.")

if __name__ == "__main__":
    asyncio.run(bootstrap())
