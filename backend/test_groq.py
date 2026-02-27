import asyncio
import os
from dotenv import load_dotenv
from groq import AsyncGroq

load_dotenv()

async def test_groq():
    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    print(f"Testing Groq with model: {model}")
    if not api_key:
        print("Error: GROQ_API_KEY is missing!")
        return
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

if __name__ == "__main__":
    asyncio.run(test_groq())
