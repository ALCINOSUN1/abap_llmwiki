"""Tests for validate_release.

Pages of type snippet/api/language/pattern must have release_min set.
"""
from pathlib import Path
from validators.validate_release import validate_release


def _write(tmp_path: Path, name: str, content: str) -> Path:
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return p


def test_snippet_with_release_min_passes(tmp_path: Path):
    p = _write(tmp_path, "SNIP.md", """---
type: snippet
id: SNIP-X-001
release_min: 7.40
---
Body.
""")
    errors = validate_release(p)
    assert errors == []


def test_snippet_missing_release_min_fails(tmp_path: Path):
    p = _write(tmp_path, "SNIP.md", """---
type: snippet
id: SNIP-X-002
---
Body.
""")
    errors = validate_release(p)
    assert any("release_min" in e for e in errors)


def test_rule_without_release_min_ok(tmp_path: Path):
    # rules technically require release_min per schemas.py, but this validator
    # covers snippet/api/language/pattern specifically per spec section 4 加强 3.
    p = _write(tmp_path, "R.md", """---
type: rule
id: R-X-001
---
Body.
""")
    errors = validate_release(p)
    assert errors == []  # validate_frontmatter will catch missing fields for rule
