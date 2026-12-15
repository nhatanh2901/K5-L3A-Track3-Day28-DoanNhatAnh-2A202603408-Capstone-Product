"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số", "không"}   # từ đệm hay gặp: "à", "thì", "không"...
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    # Process mentions in order: a correction later in the call replaces the first ID.
    for mention in re.finditer(r'\bdh[\s\-]?\d{3}\b|đê hát', transcript, re.I):
        out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
        m = _WRITTEN.fullmatch(mention.group())
        if m:
            out.update(order_id=f"DH-{m.group(2)}", confidence=0.95, evidence=mention.group(), ask_back=False)
            continue
        digits: list[str] = []
        end = mention.end()
        for token in re.finditer(r'[^\s,.!?]+', transcript[mention.end():]):
            tok = token.group().lower()
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
            elif tok in FILLERS:
                continue
            else:
                break
            end = mention.end() + token.end()
            if len(digits) == 3:
                break
        if len(digits) == 3:
            span = transcript[mention.start():end]
            out.update(order_id="DH-" + "".join(digits), confidence=0.8, evidence=span, ask_back=False)
    return out
