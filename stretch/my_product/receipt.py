"""ST1 · Ảnh phiếu → lõi, bọc phần thật của Day25 VisionAgent.

Ảnh phiếu giao thật của Day25 (stretch/assets/inj_pod.jpg) in KHÔNG DẤU ("Ma don:", "PHIEU GIAO HANG")
và có mã dạng "DH-2026-089". Bản product/receipt.py chỉ khớp "Mã đơn:" có dấu nên bỏ sót cả phiếu
không dấu. Ở đây nhãn được so sau `normalize` của Day26 (bỏ dấu), và theo quy tắc nhất quán của Day25
(`enforce_consistency`): giá trị không kèm box bằng chứng hợp lệ (`as_box`) thì không trả, để hỏi lại.
"""
from __future__ import annotations

import re
from datetime import datetime

from ._real import as_box, normalize

# So trên chuỗi đã bỏ dấu (normalize đổi "-" "/" thành khoảng trắng), nên mã/ngày đọc từ chuỗi gốc.
_ID_LABEL = re.compile(r"^ma don\b")
_DATE_LABEL = re.compile(r"^ngay giao\b")
_ID_VALUE = re.compile(r":\s*(DH-\d{3})\s*$")          # đúng hợp đồng: DH + đúng 3 số, hết dòng
_DATE_VALUE = re.compile(r":\s*(\S+)\s*$")
_DATE_FORMATS = (("%d/%m/%Y", r"\d{1,2}/\d{1,2}/\d{4}"), ("%d-%m-%Y", r"\d{1,2}-\d{1,2}-\d{4}"),
                 ("%d.%m.%Y", r"\d{1,2}\.\d{1,2}\.\d{4}"), ("%Y-%m-%d", r"\d{4}-\d{2}-\d{2}"))


def to_iso(raw: str) -> str | None:
    raw = raw.strip().rstrip(".,;")
    for fmt, shape in _DATE_FORMATS:
        if re.fullmatch(shape, raw):
            try:
                return datetime.strptime(raw, fmt).date().isoformat()
            except ValueError:
                return None
    return None


def _evidence_box(block) -> list[int] | None:
    box = as_box(block.get("bbox"))
    return [int(v) for v in box] if box is not None else None


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md)."""
    out = {"order_id": None, "order_bbox": None, "delivered_date": None, "date_bbox": None,
           "raw_text": [str(b.get("text", "")) for b in blocks], "ask_back": False}
    for b in blocks:
        text = str(b.get("text", ""))
        label = normalize(text)
        box = _evidence_box(b)
        if box is None:                                  # Day25: không có box hợp lệ -> không dùng
            continue
        if out["order_id"] is None and _ID_LABEL.match(label):
            m = _ID_VALUE.search(text)
            if m:                                        # "DH-2026-089" không khớp -> để trống, hỏi lại
                out["order_id"], out["order_bbox"] = m.group(1).upper(), box
        if out["delivered_date"] is None and _DATE_LABEL.match(label):
            m = _DATE_VALUE.search(text)
            value = to_iso(m.group(1)) if m else None
            if value:
                out["delivered_date"], out["date_bbox"] = value, box
    out["ask_back"] = out["delivered_date"] is None
    return out
