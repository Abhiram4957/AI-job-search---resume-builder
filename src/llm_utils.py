"""
llm_utils.py
------------
Shared helper for calling the Groq API with retry logic.
"""

import logging
import time

logger = logging.getLogger(__name__)

# Recommended model for Groq free tier
MODEL_NAME = "llama-3.3-70b-versatile" 

def call_llm(client, prompt: str, max_retries: int = 3) -> str:
    """
    Calls Groq with the given prompt.
    Returns the response text.
    """
    for attempt in range(1, max_retries + 1):
        try:
            # Groq uses OpenAI-compatible client.chat.completions.create
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model=MODEL_NAME,
            )
            return chat_completion.choices[0].message.content.strip()
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "rate_limit" in error_str.lower():
                wait = 20 * attempt
                logger.warning(f"Groq rate limit hit. Retrying in {wait}s...")
                time.sleep(wait)
            else:
                logger.error(f"Groq API error: {e}")
                raise
    
    raise Exception("Failed to get response from Groq after retries.")
