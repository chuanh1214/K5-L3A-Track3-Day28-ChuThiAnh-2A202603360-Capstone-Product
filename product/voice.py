"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm hay gặp. "không" KHÔNG nằm ở đây: sau "đê hát" nó là chữ số 0 (B1).
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN_HEAD = re.compile(r"đê\s+hát", re.I)
_TOKEN = re.compile(r"[^\s,.!?…]+")
N_DIGITS = 3


def _spoken_candidates(transcript: str) -> list[tuple[int, int, str]]:
    """Mọi mã đọc bằng lời ("đê hát hai không bảy"). Chỉ nhận khi đọc đủ đúng 3 chữ số."""
    out = []
    for head in _SPOKEN_HEAD.finditer(transcript):
        digits: list[str] = []
        end = head.end()
        for tok in _TOKEN.finditer(transcript, head.end()):
            gap = transcript[end:tok.start()]
            if any(ch in gap for ch in ",.!?…") and digits:
                break                          # dấu câu cắt ngang dãy số: mã đọc dở
            word = tok.group(0).lower()
            if word in WORD2DIGIT:             # xét chữ số TRƯỚC từ đệm
                digits.append(WORD2DIGIT[word])
                end = tok.end()
                if len(digits) == N_DIGITS:
                    break
            elif word in FILLERS and not digits:
                end = tok.end()
                continue
            else:
                break
        if len(digits) == N_DIGITS:
            out.append((head.start(), end, "DH-" + "".join(digits)))
    return out


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Khách tự sửa trong cùng câu ("DH-123, à nhầm, DH-321") → lấy mã nói SAU CÙNG.
    Không chắc (không có mã, đọc dở, thiếu chữ số) → order_id None, ask_back True.
    """
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    text = transcript or ""
    cands = [(m.start(), m.end(), f"DH-{m.group(2)}", 0.95) for m in _WRITTEN.finditer(text)]
    cands += [(s, e, oid, 0.8) for s, e, oid in _spoken_candidates(text)]
    if not cands:
        return out
    start, end, oid, conf = max(cands, key=lambda c: c[0])
    if len({c[2] for c in cands}) > 1:
        conf = round(conf - 0.1, 2)            # có tự sửa: vẫn lấy mã sau cùng nhưng bớt chắc
    out.update(order_id=oid, confidence=conf, evidence=text[start:end], ask_back=False)
    return out
