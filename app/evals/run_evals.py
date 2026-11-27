"""Eval gate for Operator (offline, deterministic).

A case passes when the expected tool is used AND every `must_include` substring
appears in the answer. Exit non-zero below the gate -> wire into CI.
"""

from __future__ import annotations

import json
from pathlib import Path

from app.agent import _fallback

HERE = Path(__file__).parent
EVALSET = HERE / "evalset.jsonl"
GATE = 0.8


def main() -> int:
    cases = [
        json.loads(line)
        for line in EVALSET.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    rows = []
    for case in cases:
        out = _fallback(case["question"])
        missing = [
            kw for kw in case["must_include"] if kw.lower() not in out["answer"].lower()
        ]
        tool_ok = case["expect_tool"] in out["tools"]
        passed = not missing and tool_ok
        rows.append(
            {
                "id": case["id"],
                "passed": passed,
                "tool": out["tools"],
                "missing": missing,
            }
        )

    passed = sum(1 for r in rows if r["passed"])
    total = len(rows)
    rate = passed / total if total else 0.0
    print(f"\n  operator evals · {total} cases\n")
    for r in rows:
        verdict = (
            "PASS" if r["passed"] else f"FAIL missing={r['missing']} tools={r['tool']}"
        )
        print(f"  {r['id']:<10}{verdict}")
    gate = "PASS" if rate >= GATE else "FAIL"
    print(f"\n  score {passed}/{total} = {rate:.0%} · gate {GATE:.0%} → {gate}\n")
    return 0 if rate >= GATE else 1


if __name__ == "__main__":
    raise SystemExit(main())
