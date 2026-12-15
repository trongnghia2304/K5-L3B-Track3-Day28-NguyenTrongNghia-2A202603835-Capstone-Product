"""Ảnh phiếu giao → lõi: đọc mã đơn và ngày giao kèm vùng ảnh (Ngày 25)."""
from __future__ import annotations

import re
from datetime import datetime

_ID = re.compile(r"Mã đơn:\s*(DH-\d{3})\b")
_DATE = re.compile(r"Ngày giao:\s*(\S+)")
# Các dạng ngày phiếu giao hay dùng; đầu ra LUÔN là ISO YYYY-MM-DD theo hợp đồng anh_phieu.
_DATE_FORMATS = (("%d/%m/%Y", r"\d{1,2}/\d{1,2}/\d{4}"),
                 ("%d-%m-%Y", r"\d{1,2}-\d{1,2}-\d{4}"),
                 ("%d.%m.%Y", r"\d{1,2}\.\d{1,2}\.\d{4}"),
                 ("%Y-%m-%d", r"\d{4}-\d{2}-\d{2}"))


def to_iso(raw: str) -> str | None:
    """Chuẩn hoá ngày về ISO; không đọc chắc chắn được -> None (để hỏi lại, không đoán)."""
    raw = raw.strip().rstrip(".,;")
    for fmt, shape in _DATE_FORMATS:
        if re.fullmatch(shape, raw):
            try:
                return datetime.strptime(raw, fmt).date().isoformat()
            except ValueError:
                return None
    return None


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md). """
    out = {"order_id": None, "order_bbox": None, "delivered_date": None, "date_bbox": None,
           "raw_text": [b["text"] for b in blocks], "ask_back": False}
    for b in blocks:
        m = _ID.search(b["text"])
        if m and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = m.group(1), [int(v) for v in b["bbox"]]
        d = _DATE.search(b["text"])
        if d and out["delivered_date"] is None:
            value = to_iso(d.group(1))
            if value is None:                      # nhoè hoặc dạng lạ: không chuyển chuỗi gốc xuống phần sau
                continue
            out["delivered_date"], out["date_bbox"] = value, [int(v) for v in b["bbox"]]
    out["ask_back"] = out["delivered_date"] is None
    return out
