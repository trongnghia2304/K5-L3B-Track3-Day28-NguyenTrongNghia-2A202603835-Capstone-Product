"""Phần THẬT lấy từ các lab trước của tôi (chép nguyên văn để repo chạy độc lập, không phụ thuộc repo khác).

| Hàm | Nguồn (repo @ commit) | Vai trò ở đây |
| --- | --- | --- |
| `normalize` | Day26 VoiceAgent `src/voice_agent/knowledge.py` @ a3f7c37 | Bỏ dấu, chữ thường: chịu được STT nghe sai dấu/thanh |
| `normalize_text` | Day18 MemorySystems4Agent `lab/src/vi_text.py` @ 71e810c | NFC + gộp khoảng trắng: chữ gõ dạng NFD vẫn so khớp đúng |
| `safe_user_id` | Day18 `lab/src/memory_store.py` `UserProfileStore.path_for` @ 71e810c | Từ chối ID khách không an toàn thay vì "slugify" |
| `as_box` | Day25 VisionAgent `src/lab25/parsing.py` `_as_box` @ 72533be | Box bằng chứng hợp lệ = đúng 4 số, không phải bool |
"""
from __future__ import annotations

import re
import unicodedata


# --- Day26 VoiceAgent · knowledge.normalize (nguyên văn) ---------------------------------
def normalize(text: str) -> str:
    """Chữ thường, bỏ dấu tiếng Việt, chỉ giữ chữ/số/khoảng trắng."""
    text = text.lower().replace("đ", "d")
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


# --- Day18 MemorySystems4Agent · vi_text.normalize_text (nguyên văn) -----------------------
def normalize_text(text: str) -> str:
    """Chuẩn hoá Unicode về NFC và gộp khoảng trắng."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text or "")).strip()


# --- Day18 MemorySystems4Agent · UserProfileStore.path_for (phần kiểm ID) ------------------
_SAFE_USER_ID = re.compile(r"^[\w][\w.-]{0,127}$")


def safe_user_id(user_id) -> bool:
    """Chỉ chấp nhận ID an toàn (chữ, số, `_`, `-`, `.`, không bắt đầu bằng `.`, không có `..`)."""
    user_id = str(user_id or "")
    return bool(_SAFE_USER_ID.match(user_id)) and ".." not in user_id


# --- Day25 VisionAgent · parsing._as_box (nguyên văn) -------------------------------------
def as_box(v):
    if isinstance(v, (list, tuple)) and len(v) == 4 and all(
        isinstance(x, (int, float)) and not isinstance(x, bool) for x in v
    ):
        return [float(x) for x in v]
    if isinstance(v, (list, tuple)) and len(v) == 1:
        return as_box(v[0])
    return None
