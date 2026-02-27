import asyncio
import os
from dotenv import load_dotenv
from groq import AsyncGroq
from sentence_transformers import SentenceTransformer

load_dotenv()

async def test_groq():
    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    print(f"Testing Groq with model: {model}")
    client = AsyncGroq(api_key=api_key)
    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Hello, respond with 'Ok'"}],
            max_tokens=10
        )
        print(f"Groq Success: {response.choices[0].message.content}")
    except Exception as e:
        print(f"Groq Failure: {e}")

def test_embeddings():
    model_name = "all-MiniLM-L6-v2"
    print(f"Testing Embeddings with model: {model_name}")
    try:
        model = SentenceTransformer(model_name)
        emb = model.encode("Hello world")
        print(f"Embeddings Success: Vector length {len(emb)}")
    except Exception as e:
        print(f"Embeddings Failure: {e}")

async def main():
    await test_groq()
    test_embeddings()

if __name__ == "__main__":
    asyncio.run(main())
