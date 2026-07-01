"""Tests for page_loader.

Verifies:
- Split of frontmatter and body from a markdown file with YAML frontmatter.
- Rejection of pages without frontmatter delimiters.
- YAML parsing preserves quoted [[link]] values.
"""
from pathlib import Path
import pytest
from validators.page_loader import load_page, PageParseError


def _write(tmp_path: Path, name: str, content: str) -> Path:
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return p


def test_load_page_splits_frontmatter_and_body(tmp_path: Path):
    p = _write(tmp_path, "sample.md", """---
type: rule
id: R-TEST-001
title: "Sample"
---

## Body

Hello.
""")
    fm, body = load_page(p)
    assert fm["type"] == "rule"
    assert fm["id"] == "R-TEST-001"
    assert fm["title"] == "Sample"
    assert "## Body" in body
    assert "Hello." in body


def test_load_page_preserves_wiki_links_in_yaml(tmp_path: Path):
    p = _write(tmp_path, "sample.md", """---
type: rule
sources: "[[source-a]], [[source-b]]"
---

Body.
""")
    fm, _ = load_page(p)
    assert fm["sources"] == "[[source-a]], [[source-b]]"


def test_load_page_rejects_missing_frontmatter(tmp_path: Path):
    p = _write(tmp_path, "no-fm.md", "Just body text, no frontmatter.\n")
    with pytest.raises(PageParseError, match="no frontmatter"):
        load_page(p)


def test_load_page_rejects_malformed_yaml(tmp_path: Path):
    p = _write(tmp_path, "bad-yaml.md", """---
type: rule
title: "Unclosed
---

Body
""")
    with pytest.raises(PageParseError, match="YAML"):
        load_page(p)
