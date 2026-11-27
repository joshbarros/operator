from __future__ import annotations

from typing import Any

import httpx

from app.config import settings


class LLMError(RuntimeError):
    pass


async def chat(
    messages: list[dict[str, Any]], tools: list[dict] | None = None
) -> dict[str, Any]:
    """Call an OpenAI-compatible chat completion endpoint and return the message object."""
    if not settings.llm_enabled:
        raise LLMError("No OPENROUTER_API_KEY configured")

    payload: dict[str, Any] = {
        "model": settings.openrouter_model,
        "messages": messages,
        "temperature": 0.3,
        "max_tokens": 400,
    }
    if tools:
        payload["tools"] = tools
        payload["tool_choice"] = "auto"

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{settings.openrouter_base}/chat/completions",
            headers={
                "authorization": f"Bearer {settings.openrouter_api_key}",
                "content-type": "application/json",
            },
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()

    return data["choices"][0]["message"]
