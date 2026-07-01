"""Load a markdown page with YAML frontmatter into (dict, body_str).

A page must start with `---` on line 1, followed by YAML, then `---`,
then body. Anything else raises PageParseError.
"""
from pathlib import Path
from typing import Tuple
import yaml


class PageParseError(Exception):
    """Raised when a page cannot be parsed as YAML-frontmatter + body."""


def load_page(path: Path) -> Tuple[dict, str]:
    text = Path(path).read_text(encoding="utf-8")
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        raise PageParseError(f"{path}: no frontmatter delimiter at start")

    # Normalize line endings for split
    normalized = text.replace("\r\n", "\n")
    parts = normalized.split("\n---\n", 1)
    if len(parts) != 2:
        raise PageParseError(f"{path}: no closing frontmatter delimiter")

    fm_raw = parts[0][len("---\n"):]  # strip leading ---\n
    body = parts[1].lstrip("\n")

    try:
        fm = yaml.safe_load(fm_raw)
    except yaml.YAMLError as e:
        raise PageParseError(f"{path}: YAML parse error: {e}") from e

    if not isinstance(fm, dict):
        raise PageParseError(f"{path}: frontmatter must be a YAML mapping")

    return fm, body
