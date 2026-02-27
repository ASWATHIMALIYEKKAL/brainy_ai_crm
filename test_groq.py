import asyncio
import os
from dotenv import load_dotenv
from groq import AsyncGroq

# Load .env from backend folder
load_dotenv("backend/.env")

async def test_groq():
    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    
    print(f"Testing Groq with Model: {model}")
    print(f"API Key present: {'Yes' if api_key else 'No'}")
    
    if not api_key:
        print("Error: GROQ_API_KEY is missing!")
        return

    client = AsyncGroq(api_key=api_key)
    
    try:
        print("Sending test completion request...")
        completion = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Hello, are you working?"}],
            max_tokens=10
        )
        print("Success! Response:")
        print(completion.choices[0].message.content)
    except Exception as e:
        print(f"Error connecting to Groq: {e}")

if __name__ == "__main__":
    asyncio.run(test_groq())
