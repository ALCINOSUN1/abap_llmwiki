"""Tests for validate_frontmatter.

Covers positive cases (valid rule/snippet/api pages) and negative cases
(missing required fields, wrong types, invalid enum values).
"""
from pathlib import Path
import pytest
from validators.validate_frontmatter import validate_frontmatter, FrontmatterError


def _write(tmp_path: Path, name: str, content: str) -> Path:
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return p


def test_valid_rule_passes(tmp_path: Path):
    p = _write(tmp_path, "R-TEST-001.md", """---
type: rule
id: R-TEST-001
severity: MUST
title: "Test rule"
applies_to: [select]
release_min: 7.02
style: any
sources: "[[source-a]]"
detection: "grep FOO"
extension_points: []
consumer_constraints_expected: []
confidence: high
---

## Rule
Body.
""")
    errors = validate_frontmatter(p)
    assert errors == []


def test_rule_missing_required_field_fails(tmp_path: Path):
    p = _write(tmp_path, "R-BAD-001.md", """---
type: rule
id: R-BAD-001
severity: MUST
title: "Missing style field"
applies_to: []
release_min: 7.02
sources: "[[a]]"
detection: "x"
extension_points: []
consumer_constraints_expected: []
confidence: high
---
Body.
""")
    errors = validate_frontmatter(p)
    assert any("style" in e for e in errors)


def test_rule_wrong_enum_severity_fails(tmp_path: Path):
    p = _write(tmp_path, "R-BAD-002.md", """---
type: rule
id: R-BAD-002
severity: MAYBE
title: "Bad severity"
applies_to: []
release_min: 7.02
style: any
sources: "[[a]]"
detection: "x"
extension_points: []
consumer_constraints_expected: []
confidence: high
---
Body.
""")
    errors = validate_frontmatter(p)
    assert any("severity" in e.lower() and "MAYBE" in e for e in errors)


def test_unknown_type_fails(tmp_path: Path):
    p = _write(tmp_path, "weird.md", """---
type: unknown_type
title: "Weird"
---
Body.
""")
    errors = validate_frontmatter(p)
    assert any("unknown_type" in e for e in errors)


def test_valid_api_page_passes(tmp_path: Path):
    p = _write(tmp_path, "MARA.md", """---
type: api
kind: table
name: MARA
release_min: 4.6
transactional: false
sources: "[[source-a]]"
extension_points: []
consumer_constraints_expected: []
confidence: high
---

MARA description.
""")
    errors = validate_frontmatter(p)
    assert errors == []


def test_api_wrong_kind_fails(tmp_path: Path):
    p = _write(tmp_path, "X.md", """---
type: api
kind: banana
name: X
release_min: 4.6
transactional: false
sources: "[[a]]"
extension_points: []
consumer_constraints_expected: []
confidence: high
---
Body.
""")
    errors = validate_frontmatter(p)
    assert any("kind" in e.lower() and "banana" in e for e in errors)


def test_valid_pitfall_passes(tmp_path: Path):
    p = _write(tmp_path, "PIT-X.md", """---
type: pitfall
id: PIT-X-001
title: "Test pitfall"
signals: ["symptom-1"]
severity: high
root_cause_summary: "root cause here"
sources: "[[source-a]]"
extension_points: []
consumer_constraints_expected: []
confidence: high
---

Body.
""")
    errors = validate_frontmatter(p)
    assert errors == []


def test_pitfall_invalid_severity_fails(tmp_path: Path):
    p = _write(tmp_path, "PIT-BAD.md", """---
type: pitfall
id: PIT-BAD-001
title: "Bad pitfall severity"
signals: []
severity: MUST
root_cause_summary: ""
sources: "[[a]]"
extension_points: []
consumer_constraints_expected: []
confidence: high
---
Body.
""")
    errors = validate_frontmatter(p)
    assert any("severity" in e.lower() and "MUST" in e for e in errors)


def test_source_unquoted_date_passes(tmp_path: Path):
    """PyYAML parses unquoted YYYY-MM-DD as datetime.date; schema must accept both."""
    p = _write(tmp_path, "src.md", """---
type: source
title: "S"
slug: src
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
    errors = validate_frontmatter(p)
    assert errors == []
