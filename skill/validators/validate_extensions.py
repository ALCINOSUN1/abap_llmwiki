"""Validate extension-point contract completeness.

Rules:
1. Every {{ext:KEY}} template placeholder in the body must have a matching
   entry in the frontmatter `extension_points` list.
2. Every entry in `extension_points` must be referenced by at least one
   {{ext:KEY}} in the body (declared-but-unused is an error too — avoids
   accumulating dead slots).
"""
from pathlib import Path
from typing import List, Set
import re
from validators.page_loader import load_page, PageParseError

_TEMPLATE_RE = re.compile(r"\{\{ext:([a-zA-Z0-9_]+)\}\}")


def _declared_keys(fm: dict) -> Set[str]:
    eps = fm.get("extension_points") or []
    keys: Set[str] = set()
    for ep in eps:
        if isinstance(ep, dict) and "key" in ep:
            keys.add(str(ep["key"]))
    return keys


def _used_keys(body: str) -> Set[str]:
    return set(_TEMPLATE_RE.findall(body))


def validate_extensions(path: Path) -> List[str]:
    errors: List[str] = []
    try:
        fm, body = load_page(path)
    except PageParseError as e:
        return [str(e)]

    declared = _declared_keys(fm)
    used = _used_keys(body)

    for u in used - declared:
        errors.append(f"body uses {{{{ext:{u}}}}} but not declared in extension_points")
    for d in declared - used:
        errors.append(f"extension_point '{d}' declared but not used in body")
    return errors
