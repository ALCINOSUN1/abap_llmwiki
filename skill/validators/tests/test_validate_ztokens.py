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
