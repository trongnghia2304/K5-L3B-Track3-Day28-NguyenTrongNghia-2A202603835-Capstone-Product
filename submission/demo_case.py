"""Chạy MỘT ca của slice nhóm qua trọn chuỗi và in từng bước (dùng cho demo nhịp 2, 3).

    python submission/demo_case.py --case C-014 --impl product --seed 11
    python submission/demo_case.py --case C-022 --impl baseline.product_v0 --seed 11
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import load_slice  # noqa: E402
from logix.harness import load_parts, run_slice  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", required=True)
    ap.add_argument("--impl", default="product", help="product hoặc baseline.product_v0")
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    pack = load_slice(LAB / "data" / "my_slice")
    pack["cases"] = [c for c in pack["cases"] if c["case_id"] == a.case]
    if not pack["cases"]:
        print(f"Không có ca {a.case} trong data/my_slice", file=sys.stderr)
        return 2
    case = pack["cases"][0]
    (t,) = run_slice(pack, load_parts(a.impl), seeds=[a.seed])
    s = t["steps"]
    print(f"[call]      {case['voice']['transcript']}")
    for i, b in enumerate(case["receipt"]["blocks"]):
        print(f"[image]     khối {i}: {b['text']}")
    v, r = s.get("voice", {}), s.get("receipt", {})
    print(f"[voice]     order_id={v.get('order_id')}  evidence=\"{v.get('evidence')}\"  ask_back={v.get('ask_back')}")
    print(f"[receipt]   order_id={r.get('order_id')}  delivered_date={r.get('delivered_date')}  date_bbox={r.get('date_bbox')}")
    k, m = s.get("knowledge", {}), s.get("memory", {})
    print(f"[knowledge] policy_id={k.get('policy_id')}  source={k.get('source')}  "
          f"valid {k.get('valid_from')} -> {k.get('valid_to')}")
    print(f"[memory]    prior_comp={m.get('prior_comp')}  events={len(m.get('events', []))}  notes={len(m.get('notes', []))}")
    d = s.get("decision", {})
    p = d.get("proposal") or {}
    if p:
        print(f"[model]     proposal amount={p.get('amount')}  pre_approved={p.get('pre_approved')}")
    extra = f"  reason=\"{d.get('reason')}\"" if d.get("reason") else ""
    print(f"[decision]  outcome={d.get('outcome')}  amount={d.get('amount')}  needs_approval={d.get('needs_approval')}{extra}")
    tickets = [(x["amount"], x["status"], f"approver={x['approver']}") for x in t["final_state"]["tickets"]]
    print(f"[tool]      tickets={tickets}")
    c = t["checker"]
    print(f"[checker]   read_from={c['read_from']}  pass={c['pass']}  reasons={c['reasons']}")
    if t["error"]:
        print(f"[error]     {t['error']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
