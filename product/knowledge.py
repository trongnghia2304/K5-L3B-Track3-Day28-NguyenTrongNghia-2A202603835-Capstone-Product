"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

import re
from datetime import date

from logix.world import TODAY

_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _iso_or_none(day) -> str | None:
    if not isinstance(day, str) or not _ISO.match(day):
        return None
    try:
        date.fromisoformat(day)
    except ValueError:
        return None
    return day


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    day = _iso_or_none(day)
    if day is None:
        return {"policy_id": None, "abstain": True, "reason": "ngày giao không đúng dạng ISO"}
    valid = []
    for p in policies:
        if p.get("source") != "policy_db":          # chỉ policy_db là nguồn sự thật
            continue
        vf, vt = p.get("valid_from"), p.get("valid_to")
        if isinstance(vf, str) and vf > TODAY:      # bản nháp / chưa ban hành tính đến hôm nay
            continue
        # hiệu lực cần HAI mốc: valid_from ≤ ngày ≤ valid_to (valid_to None = chưa hết hạn)
        if isinstance(vf, str) and vf <= day and (vt is None or day <= vt):
            valid.append(p)
    if not valid:
        return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
    best = max(valid, key=lambda p: p["valid_from"])  # nếu chồng lấn, lấy điều khoản mới nhất
    return {**best, "abstain": False}
