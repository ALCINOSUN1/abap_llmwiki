"""Tests for run_all end-to-end.

Verifies aggregate scanning of a wiki directory returns error list per page.
"""
from pathlib import Path
from validators.run_all import run_all_validations


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_empty_wiki_returns_no_errors(tmp_path: Path):
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    result = run_all_validations(wiki)
    assert result == {}


def test_valid_page_no_errors(tmp_path: Path):
    wiki = tmp_path / "wiki"
    _write(wiki / "api" / "MARA.md", """---
type: api
kind: table
name: MARA
release_min: 4.6
transactional: false
sources: "[[some-source]]"
extension_points: []
consumer_constraints_expected: []
confidence: high
---

MARA is the material master.
""")
    _write(wiki / "sources" / "some-source.md", """---
type: source
title: "S"
slug: some-source
source_file: raw/x
source_hash: sha256:0
lang: en
date_ingested: "2026-07-01"
key_claims: []
extracted_identifiers_count: 0
pages_derived: "[[MARA]]"
confidence: high
---
Body.
""")
    result = run_all_validations(wiki)
    assert result == {}


def test_top_level_meta_files_skipped(tmp_path: Path):
    """wiki/index.md, log.md, overview.md, overview-details.md have no frontmatter
    (they are indexes / append-only logs / narrative summaries) and must be excluded
    from typed-page validation.
    """
    wiki = tmp_path / "wiki"
    _write(wiki / "index.md", "# 9wayWIKI Index\n\nsome list.\n")
    _write(wiki / "log.md", "# Activity Log\n\n## [2026-07-01] init\n")
    _write(wiki / "overview.md", "# Overview\n\nStats.\n")
    _write(wiki / "overview-details.md", "# Overview Details\n\nProse.\n")
    result = run_all_validations(wiki)
    assert result == {}


def test_meta_filename_in_subdir_still_validated(tmp_path: Path):
    """Only wiki/ ROOT log.md is skipped. A file named log.md inside a subdir
    (unlikely in practice, but a defensive test) is still treated as a content page.
    """
    wiki = tmp_path / "wiki"
    _write(wiki / "rules" / "log.md", "# not really a rule\n")
    result = run_all_validations(wiki)
    # This file lacks frontmatter → should report an error, not be silently skipped
    assert "rules/log.md" in result


def test_broken_page_reports_errors(tmp_path: Path):
    wiki = tmp_path / "wiki"
    _write(wiki / "rules" / "R-BAD.md", """---
type: rule
id: R-BAD-001
---

Uses ZCL_LOG without extension.
""")
    result = run_all_validations(wiki)
    # Path key should be relative, errors non-empty
    assert len(result) == 1
    key = next(iter(result))
    errors = result[key]
    assert any("missing required field" in e for e in errors) or any("severity" in e for e in errors)
