"""Warn on customer-prefix identifiers (Z* / Y*) appearing as hard facts.

Whitelist:
- Inside a {{ext:...}} template block.
- On a line containing the marker "example, actual per customer" (Chinese or English).
"""
from pathlib import Path
from typing import List
import re
from validators.page_loader import load_page, PageParseError

_ZY_RE = re.compile(r"\b(Z[A-Z][A-Z0-9_]{1,30}|Y[A-Z][A-Z0-9_]{1,30})\b")
_EXAMPLE_MARKERS = [
    "example, actual per customer",
    "示例，实际以客户为准",
    "示例, 实际以客户为准",
]


def _line_is_example(line: str) -> bool:
    return any(marker in line for marker in _EXAMPLE_MARKERS)


def _strip_extension_blocks(text: str) -> str:
    return re.sub(r"\{\{ext:[^}]+\}\}", "", text)


def validate_ztokens(path: Path) -> List[str]:
    warnings: List[str] = []
    try:
        _, body = load_page(path)
    except PageParseError as e:
        return [str(e)]

    for lineno, line in enumerate(body.splitlines(), start=1):
        if _line_is_example(line):
            continue
        cleaned = _strip_extension_blocks(line)
        for m in _ZY_RE.finditer(cleaned):
            token = m.group(0)
            warnings.append(f"line {lineno}: suspicious customer-prefix token '{token}'")
    return warnings
