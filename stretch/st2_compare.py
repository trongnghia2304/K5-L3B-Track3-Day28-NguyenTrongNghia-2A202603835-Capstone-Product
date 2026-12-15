"""ST2 · So có cặp bản NGAY TRƯỚC ST2 (stretch/pre_st2, min(model, trần)) với bản hiện tại (product/,
code tính tiền, model chỉ diễn giải), trên cùng manifest. Ghi results/stretch_st2.json.

    python stretch/st2_compare.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import load_slice  # noqa: E402
from logix.harness import load_parts, run_slice  # noqa: E402
from starter.attribution import failure_table  # noqa: E402
from starter.compare import compare_runs  # noqa: E402
from starter.full_chain import summarize_runs  # noqa: E402

PACKS = {"my_slice": LAB / "data" / "my_slice", "P1": LAB / "tests" / "fixtures" / "P1",
         "P2": LAB / "tests" / "fixtures" / "P2"}
KEEP = ("pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "total_cost_vnd", "cost_per_solved_vnd")


def main() -> int:
    pre, cur = load_parts("stretch.pre_st2"), load_parts("product")
    out = {}
    for name, path in PACKS.items():
        pack = load_slice(path)
        sha = (path / "manifest.sha256").read_text(encoding="utf-8").strip()
        tb, ta = run_slice(pack, pre), run_slice(pack, cur)
        sb, sa = summarize_runs(tb), summarize_runs(ta)
        mism = [t for t in ta if (t["steps"].get("decision") or {}).get("proposal")]
        out[name] = {
            "manifest_sha256": sha,
            "before_st2": {**{k: sb[k] for k in KEEP}, "failure_table": failure_table(tb)},
            "after_st2": {**{k: sa[k] for k in KEEP}, "failure_table": failure_table(ta)},
            "compare": compare_runs(sb, sa, sha, sha, sha),
            "model_calls_after": len(mism),
            "model_disagrees_with_code_after": sum(1 for t in mism if not t["steps"]["decision"]["proposal"]
                                                   .get("matches_code", True)),
        }
        c = out[name]
        print(f"{name}: pass^3 {sb['pass_hat_k']} -> {sa['pass_hat_k']}  DECIDE "
              f"{c['before_st2']['failure_table']['DECIDE']} -> {c['after_st2']['failure_table']['DECIDE']}  "
              f"paired {c['compare']['paired']}  p={c['compare']['mcnemar_p']}  "
              f"cost/solved {sb['cost_per_solved_vnd']} -> {sa['cost_per_solved_vnd']}")
    (LAB / "results" / "stretch_st2.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
