"""Small Groq client adapter for validated JSON-only completions."""

from __future__ import annotations

import json
from typing import Any


class LLMRequestError(RuntimeError):
    """Raised when the configured LLM cannot return a JSON response."""


def request_json_completion(
    *,
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    timeout: float = 30.0,
) -> dict[str, Any]:
    """Request one JSON object from Groq with configured request timeout."""
    try:
        from groq import Groq, APITimeoutError, RateLimitError, APIConnectionError, APIError
    except ImportError as error:
        raise LLMRequestError(
            "Groq support is not installed. Run: python -m pip install -r requirements.txt"
        ) from error

    try:
        client = Groq(api_key=api_key, timeout=timeout)
        response = client.chat.completions.create(
            model=model,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = response.choices[0].message.content
        if not content:
            raise LLMRequestError("The LLM returned an empty analysis response.")
        parsed_response = json.loads(content)
        if not isinstance(parsed_response, dict):
            raise LLMRequestError("The LLM response was not a JSON object.")
        return parsed_response

    except APITimeoutError as error:
        raise LLMRequestError("The LLM request timed out. Please retry.") from error
    except RateLimitError as error:
        raise LLMRequestError("LLM rate limit reached. Please wait before retrying.") from error
    except APIConnectionError as error:
        raise LLMRequestError("Could not connect to LLM service. Check network connectivity.") from error
    except APIError as error:
        raise LLMRequestError(f"LLM service error: {error.message}") from error
    except LLMRequestError:
        raise
    except (json.JSONDecodeError, IndexError, KeyError, TypeError, ValueError) as error:
        raise LLMRequestError("The LLM returned invalid JSON.") from error
    except Exception as error:
        raise LLMRequestError(f"The LLM request failed: {error}") from error
