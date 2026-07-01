"""Tests for validate_crossrefs.

Verifies [[wiki-link]] targets can be resolved to a file within the wiki tree.
"""
from pathlib import Path
import pytest
from validators.validate_crossrefs import (
    extract_wiki_links,
    validate_crossrefs,
)


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_extract_wiki_links_finds_multiple(tmp_path: Path):
    p = tmp_path / "x.md"
    _write(p, """---
type: rule
sources: "[[source-a]], [[source-b]]"
---

Body references [[some-pattern]] and [[MARA]].
""")
    links = extract_wiki_links(p)
    assert set(links) == {"source-a", "source-b", "some-pattern", "MARA"}


def test_validate_crossrefs_all_resolved(tmp_path: Path):
    wiki = tmp_path / "wiki"
    _write(wiki / "sources" / "source-a.md", """---
type: source
title: "A"
slug: source-a
source_file: raw/x
source_hash: sha256:0
lang: en
date_ingested: 2026-07-01
key_claims: []
extracted_identifiers_count: 0
pages_derived: ""
confidence: high
---
Body.
""")
    _write(wiki / "rules" / "R-X-001.md", """---
type: rule
id: R-X-001
sources: "[[source-a]]"
---
Body.
""")
    errors = validate_crossrefs(wiki)
    # source-a is the only link; it exists → no errors
    unresolved = [e for e in errors if "unresolved" in e]
    assert unresolved == []


def test_validate_crossrefs_reports_unresolved(tmp_path: Path):
    wiki = tmp_path / "wiki"
    _write(wiki / "rules" / "R-X-001.md", """---
type: rule
id: R-X-001
sources: "[[missing-source]]"
---
Body.
""")
    errors = validate_crossrefs(wiki)
    assert any("missing-source" in e for e in errors)


def test_validate_crossrefs_matches_by_filename_stem(tmp_path: Path):
    wiki = tmp_path / "wiki"
    _write(wiki / "api" / "MARA.md", """---
type: api
kind: table
name: MARA
---
Body.
""")
    _write(wiki / "rules" / "R-Y-001.md", """---
type: rule
sources: "[[MARA]]"
---
Body.
""")
    errors = validate_crossrefs(wiki)
    unresolved = [e for e in errors if "unresolved" in e]
    assert unresolved == []


def test_validate_crossrefs_handles_crlf_frontmatter(tmp_path: Path):
    """A wiki page saved with CRLF line endings should still expose its slug."""
    wiki = tmp_path / "wiki"
    src = wiki / "sources" / "src.md"
    src.parent.mkdir(parents=True, exist_ok=True)
    # Write with CRLF line endings deliberately
    content = (
        "---\r\n"
        "type: source\r\n"
        "title: \"S\"\r\n"
        "slug: my-custom-slug\r\n"
        "source_file: raw/x\r\n"
        "source_hash: sha256:0\r\n"
        "lang: en\r\n"
        "date_ingested: \"2026-07-01\"\r\n"
        "key_claims: []\r\n"
        "extracted_identifiers_count: 0\r\n"
        "pages_derived: \"\"\r\n"
        "confidence: high\r\n"
        "---\r\n"
        "Body.\r\n"
    )
    src.write_bytes(content.encode("utf-8"))

    ref = wiki / "rules" / "R-X.md"
    ref.parent.mkdir(parents=True, exist_ok=True)
    ref.write_text(
        "---\ntype: rule\nsources: \"[[my-custom-slug]]\"\n---\nBody.\n",
        encoding="utf-8",
    )

    errors = validate_crossrefs(wiki)
    unresolved = [e for e in errors if "unresolved" in e]
    assert unresolved == []
