import asyncio
import motor.motor_asyncio
import os
from dotenv import load_dotenv

load_dotenv()

async def check_db():
    url = os.getenv("MONGODB_URL")
    db_name = os.getenv("MONGODB_DB_NAME", "brainyworks")
    print(f"Connecting to MongoDB: {url}")
    client = motor.motor_asyncio.AsyncIOMotorClient(url)
    db = client[db_name]
    
    collections = ["leads", "conversations", "messages", "knowledge_base_docs", "embeddings"]
    for coll in collections:
        count = await db[coll].count_documents({})
        print(f"Collection {coll}: {count} documents")

if __name__ == "__main__":
    asyncio.run(check_db())
