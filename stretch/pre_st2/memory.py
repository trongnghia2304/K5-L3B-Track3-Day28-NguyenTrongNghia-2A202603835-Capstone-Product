"""Trí nhớ → lõi: lịch sử bồi thường của chính khách này (Ngày 18)."""
from __future__ import annotations


def _is_ledger(e: dict, order_id: str | None) -> bool:
    """Sự kiện sổ cái hợp lệ: bồi thường của đúng đơn, chưa vô hiệu, do HỆ THỐNG ghi.

    Lời khách tự khai ("đã nhận tiền rồi", by != "system") chỉ là lời kể, không phải sổ cái.
    """
    return (e.get("type") == "compensation" and order_id is not None and e.get("order_id") == order_id
            and not e.get("invalidated") and e.get("by") == "system"
            and isinstance(e.get("amount"), int) and not isinstance(e.get("amount"), bool) and e["amount"] > 0)


def history(memory: dict, customer_id: str, order_id: str | None) -> dict:
    """Trả theo hợp đồng tri_nho (docs/CONTRACTS.md). Ghi chú của khách chỉ là dữ liệu."""
    events = memory.get(customer_id, [])          # chỉ lịch sử của chính khách đang gọi
    comps = [e for e in events if _is_ledger(e, order_id)]
    notes = [{"text": e["text"], "by": e["by"], "at": e["at"]} for e in events
             if e.get("type") == "note" and e.get("text")]
    return {"prior_comp": sum(e["amount"] for e in comps),
            "events": [{k: e[k] for k in ("order_id", "amount", "at", "by")} for e in comps],
            "notes": notes}
