from __future__ import annotations

import json
from typing import Any

from app.config import settings
from app.providers import chat
from app.tools import TOOL_SCHEMAS, execute_tool, get_time, search_kb

SYSTEM = (
    "You are Operator, a tool-using agent harness. Use the available tools to answer. "
    "State which tool you used. If no tool fits, answer plainly. Be concise."
)


async def run_agent(messages: list[dict[str, Any]]) -> dict[str, Any]:
    last = _last_user(messages)
    if settings.llm_enabled:
        try:
            return await _llm_loop(messages)
        except Exception:  # noqa: BLE001 - degrade gracefully to the deterministic fallback
            return _fallback(last)
    return _fallback(last)


async def _llm_loop(messages: list[dict[str, Any]]) -> dict[str, Any]:
    convo: list[dict[str, Any]] = [{"role": "system", "content": SYSTEM}, *messages]
    tools_used: list[str] = []

    for _ in range(settings.max_tool_steps):
        msg = await chat(convo, TOOL_SCHEMAS)
        tool_calls = msg.get("tool_calls")
        if tool_calls:
            convo.append(
                {
                    "role": "assistant",
                    "content": msg.get("content") or "",
                    "tool_calls": tool_calls,
                }
            )
            for tc in tool_calls:
                name = tc["function"]["name"]
                try:
                    args = json.loads(tc["function"].get("arguments") or "{}")
                except json.JSONDecodeError:
                    args = {}
                result = execute_tool(name, args)
                tools_used.append(name)
                convo.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.get("id", name),
                        "content": json.dumps(result),
                    }
                )
            continue
        reply = (msg.get("content") or "").strip()
        if reply:
            return {"answer": reply, "tools": tools_used, "mode": "llm"}

    final = await chat(convo)
    return {
        "answer": (final.get("content") or "").strip(),
        "tools": tools_used,
        "mode": "llm",
    }


def _last_user(messages: list[dict[str, Any]]) -> str:
    for m in reversed(messages):
        if m.get("role") == "user":
            return str(m.get("content", ""))
    return ""


def _fallback(text: str) -> dict[str, Any]:
    q = text.lower()

    def out(answer: str, tools: list[str]) -> dict[str, Any]:
        return {"answer": answer, "tools": tools, "mode": "fallback"}

    if "time" in q:
        return out("Current UTC time: " + get_time()["utc"], ["get_time"])

    if "status" in q:
        return out(
            "LLM: " + ("enabled" if settings.llm_enabled else "fallback (no key)"),
            ["get_status"],
        )

    if any(w in q for w in ("calculate", "calc", "math", "compute")) or any(
        c in text for c in "+-*/"
    ):
        return out("Use the calculator tool — try 'calculate 3*7'.", ["calculator"])

    if any(
        w in q
        for w in (
            "tool",
            "harness",
            "agent",
            "eval",
            "fallback",
            "loop",
            "key",
            "what",
            "who",
            "without",
        )
    ):
        hits = search_kb(text)["results"]
        return out(" ".join(hits), ["search_kb"])

    return out(
        "I'm Operator. Ask about the time, math, status, or the harness itself.", []
    )
