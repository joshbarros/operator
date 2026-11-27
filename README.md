# Operator

A tool-using **agent harness**: typed tools, a bounded tool loop, a deterministic fallback, and an eval gate.

![license](https://img.shields.io/badge/license-MIT-blue)
![python](https://img.shields.io/badge/python-3.11%2B-blue)
![CI](https://github.com/joshbarros/operator/actions/workflows/ci.yml/badge.svg)

The model is the engine; the harness is the car. Most "agent" demos are a prompt and a `while` loop. Operator makes the loop safe, observable and testable.

## What it is

- **Typed tools** — JSON schemas + handlers; arguments are validated, errors returned as *data*, not crashes.
- **Bounded loop** — `MAX_TOOL_STEPS` caps tool calls; on exhaustion the agent returns a final tool-free answer.
- **Deterministic fallback** — no `OPENROUTER_API_KEY`? A keyword router answers with the same tools.
- **Eval gate** — `app.evals.run_evals` scores the fallback router against a golden set; non-zero exit below 80%.

## Run

```bash
cp .env.example .env      # add OPENROUTER_API_KEY (optional)
uv run uvicorn app.main:app --reload --port 8000
uv run python -m app.evals.run_evals   # eval gate
```

## API

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | liveness |
| GET | `/tools`  | tool schemas |
| POST | `/chat`   | `{messages}` → `{answer, tools, mode}` |

## The idea

Autonomy should scale with reversibility. The harness provides the seatbelts — typed tools,
approval points, bounded retries, tracing and evals — that turn a model in a loop into something
a team can put in front of a paying customer.

## Related

This is the agent layer behind [ai.josuebarros.com](https://ai.josuebarros.com). See also
[ask-the-docs](https://github.com/joshbarros/ask-the-docs) for the retrieval/eval side.
