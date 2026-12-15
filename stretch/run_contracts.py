"""ST1 · Chạy check_contract của tôi trên stretch/contract_cases.json, so product/ (trước) với
stretch.my_product (sau). Ghi results/stretch_contracts.json.

    python stretch/run_contracts.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.contract_runner import run_all  # noqa: E402
from logix.harness import load_parts  # noqa: E402
from starter.contracts import check_contract, contract_matrix  # noqa: E402


def results_for(package: str, cases: list[dict]) -> list[dict]:
    rows = []
    for r in run_all(cases, load_parts(package)):
        v = check_contract(r["boundary"], r["output"], r["case"]) if r["error"] is None else ["crash"]
        rows.append({"id": r["id"], "boundary": r["boundary"], "kind": r["kind"], "violations": v,
                     "output": r["output"], "error": r["error"]})
    return rows


def main() -> int:
    cases = json.loads((LAB / "stretch" / "contract_cases.json").read_text(encoding="utf-8"))
    before, after = results_for("product", cases), results_for("stretch.my_product", cases)
    out = {"before_product": contract_matrix(before), "after_my_product": contract_matrix(after),
           "cases": [{"id": b["id"], "boundary": b["boundary"], "kind": b["kind"],
                      "before": b["violations"], "after": a["violations"]} for b, a in zip(before, after)]}
    (LAB / "results" / "stretch_contracts.json").write_text(json.dumps(out, ensure_ascii=False, indent=2),
                                                            encoding="utf-8")
    for c in out["cases"]:
        print(f"{c['id']:<26} trước={c['before'] or 'ĐẠT'}  sau={c['after'] or 'ĐẠT'}")
    print("failing trước:", out["before_product"]["failing"], "| sau:", out["after_my_product"]["failing"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
