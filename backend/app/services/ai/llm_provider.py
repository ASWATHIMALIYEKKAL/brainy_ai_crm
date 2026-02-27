"""
BrainyWorks – Unified AI Provider
Wraps Groq LLM for consistent usage across all services.
Implemented with auto-retry logic and token usage logging.
"""

import json
import logging
import time
import asyncio
from typing import Optional, List, Dict, Any, Union
from groq import AsyncGroq
from app.core.config import settings

logger = logging.getLogger(__name__)

class LLMProvider:
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.model = settings.GROQ_MODEL
        self._client: Optional[AsyncGroq] = None

    @property
    def client(self) -> AsyncGroq:
        if self._client is None:
            self._client = AsyncGroq(api_key=self.api_key)
        return self._client

    async def generate(
        self,
        prompt: str,
        system_prompt: str = "You are a senior sales AI assistant for BrainyWorks.",
        temperature: float = 0.7,
        max_tokens: int = 2048,
        structured: bool = False,
        retries: int = 3
    ) -> Union[str, Dict[str, Any]]:
        """
        Generate a text or JSON response from the LLM with auto-retry.
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        attempt = 0
        while attempt < retries:
            try:
                response_format = {"type": "json_object"} if structured else None
                
                start_time = time.time()
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    response_format=response_format
                )
                end_time = time.time()
                
                content = response.choices[0].message.content
                
                # Log usage
                usage = response.usage
                logger.info(
                    f"AI Generate | Model: {self.model} | "
                    f"Prompt Tokens: {usage.prompt_tokens} | "
                    f"Completion Tokens: {usage.completion_tokens} | "
                    f"Duration: {end_time - start_time:.2f}s"
                )

                if structured:
                    try:
                        return json.loads(content)
                    except json.JSONDecodeError:
                        logger.warning(f"Invalid JSON received from AI (Attempt {attempt+1}/{retries}). Retrying...")
                        attempt += 1
                        continue
                
                return content

            except Exception as e:
                logger.error(f"LLM generation error (Attempt {attempt+1}/{retries}): {e}")
                attempt += 1
                if attempt >= retries:
                    raise Exception(f"AI Service Unavailable after {retries} attempts: {str(e)}")
                await asyncio.sleep(1) # Simple backoff

        return {} if structured else ""

# Singleton instance
ai_provider = LLMProvider()
