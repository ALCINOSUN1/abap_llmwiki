"""List ingest status for every file under raw/.

Reads all files in raw/**/* and checks whether a matching wiki/sources/
page exists (by source_file frontmatter field). Prints a table:

    STATUS   FILE                                   SOURCE_PAGE
    -------  -------------------------------------  -----------------------
    ingested raw/sap_docs/select-for-all-entries.md summary-select-for-all-entries-seed
    pending  raw/internal_docs/coding-standard.pptx (none)

Exit 0 always (informational, not a validator).
"""

from __future__ import annotations

import sys
from pathlib import Path

# Reuse page_loader if available; otherwise inline minimal frontmatter parse.
_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "skill"))

try:
    from validators.page_loader import load_page  # type: ignore
except Exception:  # pragma: no cover — defensive fallback
    import yaml

    def load_page(path: Path):
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---"):
            return {}, text
        end = text.find("\n---", 3)
        if end < 0:
            return {}, text
        fm = yaml.safe_load(text[3:end]) or {}
        body = text[end + 4 :].lstrip("\n")
        return fm, body


RAW_ROOT = _ROOT / "raw"
SOURCES_ROOT = _ROOT / "wiki" / "sources"


def build_source_index() -> dict[str, str]:
    """Map raw file path (as declared in frontmatter `source_file`) → source page stem."""
    idx: dict[str, str] = {}
    if not SOURCES_ROOT.exists():
        return idx
    for p in SOURCES_ROOT.glob("*.md"):
        try:
            fm, _ = load_page(p)
        except Exception:
            continue
        sf = fm.get("source_file")
        if isinstance(sf, str):
            idx[sf.strip().replace("\\", "/")] = p.stem
    return idx


def list_raw_files() -> list[Path]:
    if not RAW_ROOT.exists():
        return []
    return sorted(
        p
        for p in RAW_ROOT.rglob("*")
        if p.is_file() and p.name != ".gitkeep"
    )


def main() -> int:
    idx = build_source_index()
    raws = list_raw_files()
    if not raws:
        print("(no raw material yet — raw/ is empty except .gitkeep)")
        return 0

    print(f"{'STATUS':<9} {'FILE':<50} SOURCE_PAGE")
    print(f"{'-' * 9} {'-' * 50} {'-' * 30}")
    for p in raws:
        rel = p.relative_to(_ROOT).as_posix()
        stem = idx.get(rel)
        status = "ingested" if stem else "pending"
        page = stem if stem else "(none)"
        print(f"{status:<9} {rel:<50} {page}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
