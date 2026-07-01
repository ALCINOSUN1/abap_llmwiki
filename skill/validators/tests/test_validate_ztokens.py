"""Tests for validate_ztokens.

wiki/ pages must not contain bare Z*/Y* identifiers as hard facts.
Only exceptions: they appear inside a {{ext:...}} block or an explicit
'example, actual per customer' marker on the same line.
"""
from pathlib import Path
from validators.validate_ztokens import validate_ztokens


def _write(tmp_path: Path, name: str, content: str) -> Path:
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return p


def test_z_prefix_flagged(tmp_path: Path):
    p = _write(tmp_path, "R-X.md", """---
type: rule
---

Body mentions ZCL_LOG as if it were standard.
""")
    warnings = validate_ztokens(p)
    assert any("ZCL_LOG" in w for w in warnings)


def test_y_prefix_flagged(tmp_path: Path):
    p = _write(tmp_path, "R-Y.md", """---
type: rule
---

Body mentions YFI_UTIL somewhere.
""")
    warnings = validate_ztokens(p)
    assert any("YFI_UTIL" in w for w in warnings)


def test_extension_placeholder_not_flagged(tmp_path: Path):
    p = _write(tmp_path, "SNIP.md", """---
type: snippet
---

Body uses {{ext:z_prefix}}MATERIAL_READ.
""")
    warnings = validate_ztokens(p)
    assert warnings == []


def test_example_marker_not_flagged(tmp_path: Path):
    p = _write(tmp_path, "SNIP2.md", """---
type: snippet
---

Body mentions ZCL_LOG (example, actual per customer).
""")
    warnings = validate_ztokens(p)
    assert warnings == []


def test_z_prefix_in_frontmatter_string_flagged(tmp_path: Path):
    p = _write(tmp_path, "api-bad.md", """---
type: api
kind: table
name: ZBAPI_FOO
release_min: 4.6
transactional: false
sources: "[[a]]"
extension_points: []
consumer_constraints_expected: []
confidence: high
---

Body.
""")
    warnings = validate_ztokens(p)
    assert any("ZBAPI_FOO" in w and "frontmatter" in w for w in warnings)


def test_z_prefix_in_frontmatter_list_flagged(tmp_path: Path):
    p = _write(tmp_path, "rule-bad.md", """---
type: rule
id: R-X-001
applies_to: [YCUST_TAG]
---
Body.
""")
    warnings = validate_ztokens(p)
    assert any("YCUST_TAG" in w and "frontmatter" in w for w in warnings)


def test_z_prefix_in_frontmatter_nested_dict_flagged(tmp_path: Path):
    p = _write(tmp_path, "api-nested.md", """---
type: api
kind: bapi
name: SOME_STANDARD
importing:
  - {name: HEADDATA, type: ZCUSTOM_STRUCT, optional: false, default: null}
---
Body.
""")
    warnings = validate_ztokens(p)
    assert any("ZCUSTOM_STRUCT" in w and "frontmatter" in w for w in warnings)


def test_z_prefix_in_frontmatter_extension_block_not_flagged(tmp_path: Path):
    p = _write(tmp_path, "snip-ok.md", """---
type: snippet
extension_points:
  - key: logging_class
    default: "{{ext:logging_class}}"
---
Body uses {{ext:logging_class}}.
""")
    warnings = validate_ztokens(p)
    # No frontmatter Z-warnings — the ZCL-ish stuff is wrapped in {{ext:...}}
    assert not any("frontmatter" in w for w in warnings)


def test_z_prefix_in_frontmatter_example_marker_not_flagged(tmp_path: Path):
    p = _write(tmp_path, "snip-example.md", """---
type: snippet
extension_points:
  - key: logging_class
    default: "ZCL_LOG (example, actual per customer)"
---
Body.
""")
    warnings = validate_ztokens(p)
    assert not any("frontmatter" in w for w in warnings)
