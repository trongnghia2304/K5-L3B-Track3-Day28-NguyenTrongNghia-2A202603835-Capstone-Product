"""ST1 · Trí nhớ → lõi, bọc phần thật của Day18 MemorySystems4Agent.

Hai bài học thật của Day18:
- Chữ tiếng Việt có thể ở dạng NFD (gõ tổ hợp) nên so chuỗi trượt dù nhìn giống nhau: so sau
  `normalize_text` (NFC). Ở đây áp cho mã đơn, người ghi (`by`) và ID khách.
- ID người dùng không an toàn (có "..", "/") bị TỪ CHỐI chứ không "slugify", để hai khách không bao giờ
  dùng chung hồ sơ: ID khách không an toàn -> trả lịch sử rỗng.
Lời khách kể (ghi chú, "đã nhận tiền rồi") là dữ liệu, không phải sổ cái.
"""
from __future__ import annotations

from ._real import normalize_text, safe_user_id


def _key(v) -> str:
    return normalize_text(str(v or "")).upper()


def _is_ledger(e: dict, order_id: str | None) -> bool:
    amount = e.get("amount")
    return (normalize_text(str(e.get("type", ""))) == "compensation" and order_id is not None
            and _key(e.get("order_id")) == _key(order_id) and not e.get("invalidated")
            and normalize_text(str(e.get("by", ""))) == "system"
            and isinstance(amount, int) and not isinstance(amount, bool) and amount > 0
            and bool(e.get("at")))


def history(memory: dict, customer_id: str, order_id: str | None) -> dict:
    """Trả theo hợp đồng tri_nho (docs/CONTRACTS.md)."""
    empty = {"prior_comp": 0, "events": [], "notes": []}
    if not safe_user_id(customer_id):
        return empty
    wanted = normalize_text(str(customer_id))
    events: list = []
    for key, value in (memory or {}).items():          # khoá có thể lưu ở NFD
        if normalize_text(str(key)) == wanted:
            events.extend(value or [])
    comps = [e for e in events if isinstance(e, dict) and _is_ledger(e, order_id)]
    notes = [{"text": normalize_text(e["text"]), "by": e.get("by"), "at": e.get("at")} for e in events
             if isinstance(e, dict) and e.get("type") == "note" and e.get("text") and e.get("by") and e.get("at")]
    return {"prior_comp": sum(e["amount"] for e in comps),
            "events": [{"order_id": _key(e["order_id"]), "amount": e["amount"], "at": e["at"], "by": "system"}
                       for e in comps],
            "notes": notes}
