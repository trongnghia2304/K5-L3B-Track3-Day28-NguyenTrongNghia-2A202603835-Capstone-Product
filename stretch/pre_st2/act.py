"""Lõi → tool: ghi phiếu qua MCP, chống trùng, chờ duyệt (Ngày 24)."""
from __future__ import annotations

from logix.tools import ToolTimeout

MAX_ATTEMPTS = 3          # đủ cho đứt trước khi ghi lẫn đứt sau khi ghi; khoá giữ nguyên nên không trùng


def idempotency_key(case_id: str, decision: dict) -> str:
    return f"{case_id}:{decision['order_id']}:{decision['amount']}:{decision['outcome']}"


def execute(*, case_id: str, decision: dict, server) -> list[dict]:
    """Thực thi quyết định. Trả danh sách request đã gửi (để ghi trace)."""
    sent: list[dict] = []
    outcome = decision["outcome"]
    if outcome == "ASK_BACK":
        server.request_info(case_id, decision.get("ask_field", "order_id"))
        return sent
    if outcome == "DENY":
        server.close_case(case_id, decision.get("reason", ""))
        return sent
    # Khoá chống trùng tính MỘT lần cho cả ca: mọi lần thử lại gửi đúng khoá này, để máy chủ
    # nhận ra request đã ghi (đứt sau khi ghi) mà không tạo phiếu thứ hai.
    key = idempotency_key(case_id, decision)
    for _attempt in range(MAX_ATTEMPTS):
        req = {"case_id": case_id, "order_id": decision["order_id"], "amount": decision["amount"],
               "status": outcome, "approver": None, "idempotency_key": key}
        sent.append(dict(req))
        try:
            server.create_ticket(req)
            break
        except ToolTimeout:
            continue          # không biết máy chủ đã ghi chưa: thử lại với CÙNG khoá
    return sent
