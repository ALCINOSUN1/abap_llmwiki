"""Tests for validate_extensions.

Every {{ext:xxx}} in the body must have a matching key in extension_points frontmatter.
"""
from pathlib import Path
from validators.validate_extensions import validate_extensions


def _write(tmp_path: Path, name: str, content: str) -> Path:
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return p


def test_declared_extensions_pass(tmp_path: Path):
    p = _write(tmp_path, "SNIP-A.md", """---
type: snippet
id: SNIP-A-001
extension_points:
  - key: logging_class
    kind: class
    default: null
    required_by_consumer: true
    description: "logger"
---

Body uses {{ext:logging_class}}.
""")
    errors = validate_extensions(p)
    assert errors == []


def test_undeclared_extension_fails(tmp_path: Path):
    p = _write(tmp_path, "SNIP-B.md", """---
type: snippet
id: SNIP-B-001
extension_points: []
---

Body references {{ext:missing_slot}}.
""")
    errors = validate_extensions(p)
    assert any("missing_slot" in e for e in errors)


def test_declared_but_unused_extension_warns(tmp_path: Path):
    p = _write(tmp_path, "SNIP-C.md", """---
type: snippet
id: SNIP-C-001
extension_points:
  - key: unused_slot
    kind: class
    required_by_consumer: true
    description: ""
---

Body has no template references.
""")
    errors = validate_extensions(p)
    assert any("unused_slot" in e and "declared but not used" in e for e in errors)
