"""Ensure release_min is present for page types where AI code-gen needs it.

Applies to: snippet, api, language, pattern.
"""
from pathlib import Path
from typing import List
from validators.page_loader import load_page, PageParseError

_REQUIRES_RELEASE = {"snippet", "api", "language", "pattern"}


def validate_release(path: Path) -> List[str]:
    try:
        fm, _ = load_page(path)
    except PageParseError as e:
        return [str(e)]
    page_type = fm.get("type")
    if page_type not in _REQUIRES_RELEASE:
        return []
    if "release_min" not in fm or fm["release_min"] in (None, ""):
        return [f"page type '{page_type}' missing required field 'release_min'"]
    return []
