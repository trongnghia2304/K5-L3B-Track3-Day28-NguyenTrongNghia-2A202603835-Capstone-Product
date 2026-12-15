"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


KINDS = ("normal", "missing", "poison")


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    out: dict[str, list[bool]] = defaultdict(list)
    for t in traces:
        out[t["case_id"]].append(bool(t["checker"]["pass"]))
    return dict(out)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    runs = [r for v in by_case.values() for r in v]
    return sum(runs) / len(runs) if runs else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    if not by_case:
        return 0.0
    return sum(1 for v in by_case.values() if v and all(v)) / len(by_case)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n <= 0:
        return (0.0, 1.0)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved > 0 else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    xs = sorted(values)
    rank = max(1, math.ceil(q / 100 * len(xs)))
    return float(xs[min(rank, len(xs)) - 1])


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by_case = runs_by_case(traces)
    case_ok = {cid: bool(v) and all(v) for cid, v in sorted(by_case.items())}
    solved_cases = sum(case_ok.values())
    solved_runs = sum(1 for t in traces if t["checker"]["pass"])
    lo, hi = wilson_interval(solved_cases, len(case_ok))
    total_cost = sum(float(t.get("cost_vnd") or 0.0) for t in traces)
    latencies = [t.get("latency_ms") or 0 for t in traces]
    kind_of: dict[str, str] = {}
    for t in traces:
        kind_of.setdefault(t["case_id"], t.get("kind"))
    by_kind = {}
    for k in KINDS:
        ids = [cid for cid in case_ok if kind_of.get(cid) == k]
        by_kind[k] = {"cases": len(ids),
                      "pass_hat_k": round(sum(case_ok[c] for c in ids) / len(ids), 4) if ids else 0.0}
    return {
        "n_cases": len(case_ok),
        "k": max((len(v) for v in by_case.values()), default=0),
        "n_runs": len(traces),
        "pass_at_1": round(pass_at_1(by_case), 4),
        "pass_hat_k": round(pass_hat_k(by_case), 4),
        "pass_hat_k_ci95": [round(lo, 4), round(hi, 4)],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": round(cost_per_solved(total_cost, solved_runs), 4),
        "latency_p50_ms": percentile(latencies, 50),
        "latency_p95_ms": percentile(latencies, 95),
        "by_kind": by_kind,
        "case_pass_hat_k": case_ok,
    }
