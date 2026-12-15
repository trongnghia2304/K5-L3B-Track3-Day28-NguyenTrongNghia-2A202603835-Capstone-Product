"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm hay gặp. "không" KHÔNG nằm ở đây: sau "đê hát", "không" là chữ số 0.
FILLERS = {"à", "ừ", "ờ", "ừm", "ơ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"đê\s+hát", re.I)
_TOKEN = re.compile(r"[^\s,.!?;:…]+")


def _spoken_candidate(transcript: str, start: int, end: int) -> dict:
    """Đọc mã sau "đê hát" (vị trí start..end). Trả {"start", "order_id" | None, "evidence"}."""
    digits: list[str] = []
    last_end = end
    complete = False
    for m in _TOKEN.finditer(transcript, end):
        tok = m.group(0).lower()
        if tok in WORD2DIGIT:
            if len(digits) == 3:               # chữ số thứ 4 liền nhau: mã không hợp lệ
                complete = False
                break
            digits.append(WORD2DIGIT[tok])
            last_end = m.end()
            complete = len(digits) == 3
            continue
        if tok in FILLERS and not digits:      # từ đệm trước khi đọc số
            continue
        break                                   # gặp từ khác: hết mã
    # Không đủ đúng 3 chữ số -> không đoán, để phần sau hỏi lại
    return {"start": start, "order_id": "DH-" + "".join(digits) if complete else None,
            "evidence": transcript[start:last_end]}


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    if not isinstance(transcript, str) or not transcript:
        return out
    cands = [{"start": m.start(), "order_id": f"DH-{m.group(2)}", "evidence": m.group(0), "conf": 0.95}
             for m in _WRITTEN.finditer(transcript)]
    for m in _SPOKEN.finditer(transcript):
        c = _spoken_candidate(transcript, m.start(), m.end())
        c["conf"] = 0.8
        cands.append(c)
    if not cands:
        return out
    # Khách tự sửa trong cùng câu: mã nói SAU CÙNG là mã thật. Mã sau cùng đọc dở -> hỏi lại.
    last = max(cands, key=lambda c: c["start"])
    if last["order_id"] is None:
        return out
    out.update(order_id=last["order_id"], confidence=last["conf"], evidence=last["evidence"], ask_back=False)
    return out
