"""Validate that every [[wiki-link]] in the wiki resolves to a page.

Resolution:
1. Match by filename stem (e.g. `[[MARA]]` matches `wiki/api/MARA.md`).
2. If not found, match by `slug:` frontmatter field.
Returns list of error strings.
"""
from pathlib import Path
from typing import List, Set
import re
import yaml

_LINK_RE = re.compile(r"\[\[([^\]]+)\]\]")


def extract_wiki_links(path: Path) -> List[str]:
    text = Path(path).read_text(encoding="utf-8")
    return _LINK_RE.findall(text)


def _collect_targets(wiki_root: Path) -> Set[str]:
    targets: Set[str] = set()
    for md in wiki_root.rglob("*.md"):
        targets.add(md.stem)
        # Try to read slug from frontmatter
        try:
            text = md.read_text(encoding="utf-8")
            text = text.replace("\r\n", "\n")
            if text.startswith("---"):
                parts = text.split("\n---\n", 1)
                if len(parts) == 2:
                    fm = yaml.safe_load(parts[0][4:])
                    if isinstance(fm, dict) and "slug" in fm and fm["slug"]:
                        targets.add(str(fm["slug"]))
        except Exception:
            pass  # invalid frontmatter → let validate_frontmatter catch it
    return targets


def validate_crossrefs(wiki_root: Path) -> List[str]:
    errors: List[str] = []
    targets = _collect_targets(wiki_root)
    for md in wiki_root.rglob("*.md"):
        for link in extract_wiki_links(md):
            if link not in targets:
                rel = md.relative_to(wiki_root)
                errors.append(f"{rel}: unresolved link [[{link}]]")
    return errors
