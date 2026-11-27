from __future__ import annotations

import ast
from datetime import UTC, datetime
from typing import Any

from app.config import settings

TOOL_SCHEMAS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "Get the current UTC time.",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a math expression safely (e.g. '3*7+1').",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_kb",
            "description": "Search the internal knowledge base about this harness.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_status",
            "description": "Return service status (whether the LLM is enabled).",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
    },
]

KB = [
    "Operator is a tool-using agent harness: typed tools, a bounded tool loop, a deterministic fallback, and an eval gate.",
    "Tools are declared as JSON schemas; arguments are validated before execution and errors are returned as data, not crashes.",
    "The loop is bounded by MAX_TOOL_STEPS. On exhaustion, the agent returns a final tool-free answer.",
    "If no LLM key is set, a deterministic keyword router answers using the same tools (fallback mode).",
    "The eval gate runs app.evals.run_evals against a golden set and exits non-zero below the threshold.",
]

_ALLOWED = {
    ast.Expression,
    ast.BinOp,
    ast.UnaryOp,
    ast.Constant,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.Pow,
    ast.USub,
    ast.Mod,
}


def _safe_eval(expr: str) -> float:
    tree = ast.parse(expr, mode="eval")
    for node in ast.walk(tree):
        if type(node) not in _ALLOWED:
            raise ValueError("disallowed expression")
    return eval(compile(tree, "<expr>", "eval"), {"__builtins__": {}}, {})


def get_time() -> dict[str, Any]:
    return {"utc": datetime.now(UTC).isoformat()}


def calculator(expression: str) -> dict[str, Any]:
    try:
        return {"result": _safe_eval(expression)}
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


def search_kb(query: str) -> dict[str, Any]:
    q = query.lower()
    hits = [t for t in KB if any(w in t.lower() for w in q.split())]
    return {
        "results": hits[:3]
        if hits
        else ["No match. Ask about tools, the loop, fallback or evals."]
    }


def get_status() -> dict[str, Any]:
    return {
        "service": "operator",
        "version": "0.1.0",
        "llm": "enabled" if settings.llm_enabled else "fallback",
    }


TOOL_FUNCS = {
    "get_time": get_time,
    "calculator": calculator,
    "search_kb": search_kb,
    "get_status": get_status,
}


def execute_tool(name: str, args: dict[str, Any] | None) -> dict[str, Any]:
    fn = TOOL_FUNCS.get(name)
    if not fn:
        return {"error": f"unknown tool '{name}'"}
    try:
        return fn(**(args or {}))
    except Exception as exc:  # noqa: BLE001 - tool errors are data
        return {"error": f"{type(exc).__name__}: {exc}"}
