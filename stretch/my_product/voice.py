"""ST1 · Giọng nói → lõi, bọc phần thật của Day26 VoiceAgent.

Transcript STT thật của Day26 (logs/transcript-*.jsonl) hay sai dấu, sai thanh: "tạn rú" (tạm trú),
"hộ chiến" (hộ chiếu), "mắc cân cước" (mất căn cước). Bản product/voice.py so khớp đúng dấu
("đê hát", "không"...) nên gãy khi STT ra "đê hắt" hay "de hat". Ở đây mỗi từ được so sau khi qua
`normalize` của Day26 (bỏ dấu), còn bằng chứng (`evidence`) vẫn cắt từ transcript gốc.
"""
from __future__ import annotations

import re

from ._real import normalize

# Khoá đã bỏ dấu bằng normalize() của Day26.
WORD2DIGIT = {"khong": "0", "linh": "0", "mot": "1", "hai": "2", "ba": "3", "bon": "4", "tu": "4",
              "nam": "5", "lam": "5", "sau": "6", "bay": "7", "bai": "7", "tam": "8", "chin": "9"}
FILLERS = {"a", "u", "o", "um", "thi", "la", "so"}
HAT = {"hat", "hac"}                 # STT hay nghe "hát" thành "hắt", "hác"
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b(?![\-\d])", re.I)
_TOKEN = re.compile(r"[^\s,.!?;:…]+")


def _tokens(transcript: str):
    """(từ đã bỏ dấu, start, end) theo vị trí trên transcript GỐC."""
    return [(normalize(m.group(0)), m.start(), m.end()) for m in _TOKEN.finditer(transcript)]


def _spoken(transcript: str) -> list[dict]:
    toks = _tokens(transcript)
    out = []
    for i in range(len(toks) - 1):
        if toks[i][0] != "de" or toks[i + 1][0] not in HAT:
            continue
        start, end = toks[i][1], toks[i + 1][2]
        digits: list[str] = []
        complete = False
        for norm, _, tok_end in toks[i + 2:]:
            if norm in WORD2DIGIT:
                if len(digits) == 3:           # chữ số thứ 4 liền nhau: mã không hợp lệ
                    complete = False
                    break
                digits.append(WORD2DIGIT[norm])
                end, complete = tok_end, len(digits) == 3
                continue
            if norm in FILLERS and not digits:
                continue
            break
        out.append({"start": start, "order_id": "DH-" + "".join(digits) if complete else None,
                    "evidence": transcript[start:end], "conf": 0.75})
    return out


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    if not isinstance(transcript, str) or not transcript.strip():
        return out
    cands = [{"start": m.start(), "order_id": f"DH-{m.group(2)}", "evidence": m.group(0), "conf": 0.95}
             for m in _WRITTEN.finditer(transcript)]
    cands += _spoken(transcript)
    if not cands:
        return out
    # Khách tự sửa (hoặc tiếng bot lọt vào micro, như log Day26): mã nói SAU CÙNG là mã thật.
    last = max(cands, key=lambda c: c["start"])
    if last["order_id"] is None:
        return out
    out.update(order_id=last["order_id"], confidence=last["conf"], evidence=last["evidence"], ask_back=False)
    return out
