# 9wayWIKI 实施计划 — Part 2：验证脚本 + 单元测试

**承接：** `2026-07-01-abap-wiki.md`（Part 1 任务 1–3 已完成）

**本片目标：** 建立 wiki schema 的**可执行契约** —— Python 验证脚本 + pytest 单元测试。首版 seed 内容必须通过这些验证脚本。

**Tech Stack:** Python 3.10+、PyYAML、pytest

**为什么先写验证脚本再写示例内容：**
1. 验证脚本是 schema 的"活文档"，比 markdown 描述更精确
2. TDD 原则：seed 内容是"被测代码"，验证脚本是"测试" —— 测试先行
3. 每类页面 schema 有细微差异，写脚本时会强迫我们对齐 spec

---

### Task 4: 安装 Python 依赖 + 创建 pytest 配置

**Files:**
- Create: `skill/validators/requirements.txt`
- Create: `skill/validators/pytest.ini`
- Create: `skill/validators/__init__.py`
- Create: `skill/validators/tests/__init__.py`

- [ ] **Step 1: 写 requirements.txt**

Write to `skill/validators/requirements.txt`:

```
pyyaml>=6.0
pytest>=7.0
```

- [ ] **Step 2: 安装依赖**

Run:
```bash
python -m pip install -r "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill/validators/requirements.txt"
```

Expected: `Successfully installed pyyaml-... pytest-...` 或"already satisfied"。

- [ ] **Step 3: 写 pytest.ini**

Write to `skill/validators/pytest.ini`:

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short
```

- [ ] **Step 4: 创建 `__init__.py` 让脚本可被作为包导入**

Write to `skill/validators/__init__.py`:

```python
"""9wayWIKI schema validators.

Executable contract for the wiki page schemas defined in
docs/superpowers/specs/2026-07-01-abap-wiki-design.md.
"""
```

Write to `skill/validators/tests/__init__.py`:

```python
```

（空文件，仅用于让 pytest 识别为包）

- [ ] **Step 5: 验证 pytest 可运行**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill/validators" && python -m pytest --version
```

Expected: `pytest 7.x.x` 或更高版本号。

- [ ] **Step 6: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add skill/validators/requirements.txt skill/validators/pytest.ini skill/validators/__init__.py skill/validators/tests/__init__.py && \
git commit -m "chore: add validator package skeleton with pytest config"
```

---

### Task 5: 通用工具模块 `page_loader.py`（读取 wiki 页 + 拆 frontmatter）

**Files:**
- Create: `skill/validators/page_loader.py`
- Test: `skill/validators/tests/test_page_loader.py`

- [ ] **Step 1: 写失败的测试**

Write to `skill/validators/tests/test_page_loader.py`:

```python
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
```

- [ ] **Step 2: 运行测试确认失败**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && python -m pytest validators/tests/test_page_loader.py -v
```

Expected: FAIL，错误消息包含 `ModuleNotFoundError: No module named 'validators.page_loader'`。

- [ ] **Step 3: 实现 `page_loader.py`**

Write to `skill/validators/page_loader.py`:

```python
"""Load a markdown page with YAML frontmatter into (dict, body_str).

A page must start with `---` on line 1, followed by YAML, then `---`,
then body. Anything else raises PageParseError.
"""
from pathlib import Path
from typing import Tuple
import yaml


class PageParseError(Exception):
    """Raised when a page cannot be parsed as YAML-frontmatter + body."""


def load_page(path: Path) -> Tuple[dict, str]:
    text = Path(path).read_text(encoding="utf-8")
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        raise PageParseError(f"{path}: no frontmatter delimiter at start")

    # Normalize line endings for split
    normalized = text.replace("\r\n", "\n")
    parts = normalized.split("\n---\n", 1)
    if len(parts) != 2:
        raise PageParseError(f"{path}: no closing frontmatter delimiter")

    fm_raw = parts[0][len("---\n"):]  # strip leading ---\n
    body = parts[1].lstrip("\n")

    try:
        fm = yaml.safe_load(fm_raw)
    except yaml.YAMLError as e:
        raise PageParseError(f"{path}: YAML parse error: {e}") from e

    if not isinstance(fm, dict):
        raise PageParseError(f"{path}: frontmatter must be a YAML mapping")

    return fm, body
```

- [ ] **Step 4: 运行测试确认通过**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && python -m pytest validators/tests/test_page_loader.py -v
```

Expected: 4 passed。

- [ ] **Step 5: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add skill/validators/page_loader.py skill/validators/tests/test_page_loader.py && \
git commit -m "feat(validators): add page_loader for frontmatter+body split"
```

---

### Task 6: `validate_frontmatter.py` — 每类页 schema 校验

**Files:**
- Create: `skill/validators/schemas.py`
- Create: `skill/validators/validate_frontmatter.py`
- Test: `skill/validators/tests/test_validate_frontmatter.py`

**说明：** 此任务定义 8 类页面的最小必填字段集合（对应 spec section 6）。首版**只做必填字段存在性 + 类型初步检查**，不做深度业务规则验证（那由后续 validate_*.py 分工处理）。

- [ ] **Step 1: 写 schemas 定义（作为纯数据）**

Write to `skill/validators/schemas.py`:

```python
"""Minimal required-field schemas per page type.

Each entry lists (field_name, expected_python_type_or_tuple).
list means "list of anything"; dict means "mapping".
None means "must be present, can be any/null value".
"""
from typing import Any, Dict, List, Tuple

FieldSpec = Tuple[str, Any]  # (name, type)

RULE_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("id", str),
    ("severity", str),
    ("title", str),
    ("applies_to", list),
    ("release_min", (int, float, str)),
    ("style", str),
    ("sources", str),
    ("detection", str),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
    ("confidence", str),
]

SNIPPET_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("id", str),
    ("title", str),
    ("release_min", (int, float, str)),
    ("style", str),
    ("depends_on", str),
    ("enforces_rules", str),
    ("inputs", list),
    ("outputs", list),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
    ("confidence", str),
]

API_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("kind", str),
    ("name", str),
    ("release_min", (int, float, str)),
    ("transactional", bool),
    ("sources", str),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
    ("confidence", str),
]

LANGUAGE_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("title", str),
    ("aliases", list),
    ("category", str),
    ("release_min", (int, float, str)),
    ("sources", str),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
    ("confidence", str),
]

PATTERN_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("title", str),
    ("problem", str),
    ("applies_to", list),
    ("release_min", (int, float, str)),
    ("uses_api", str),
    ("enforces_rules", str),
    ("sources", str),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
    ("confidence", str),
]

PITFALL_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("id", str),
    ("title", str),
    ("signals", list),
    ("severity", str),
    ("root_cause_summary", str),
    ("sources", str),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
    ("confidence", str),
]

SOURCE_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("title", str),
    ("slug", str),
    ("source_file", str),
    ("source_hash", str),
    ("lang", str),
    ("date_ingested", str),
    ("key_claims", list),
    ("extracted_identifiers_count", int),
    ("pages_derived", str),
    ("confidence", str),
]

SYNTHESIS_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("title", str),
    ("question", str),
    ("sources", str),
    ("filed_from", str),
    ("date", str),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
]

SCHEMA_BY_TYPE: Dict[str, List[FieldSpec]] = {
    "rule": RULE_REQUIRED,
    "snippet": SNIPPET_REQUIRED,
    "api": API_REQUIRED,
    "language": LANGUAGE_REQUIRED,
    "pattern": PATTERN_REQUIRED,
    "pitfall": PITFALL_REQUIRED,
    "source": SOURCE_REQUIRED,
    "synthesis": SYNTHESIS_REQUIRED,
}

# Enum values for constrained fields
ENUM_VALUES: Dict[str, set] = {
    "severity": {"MUST", "SHOULD", "MUST_NOT"},
    "style": {"any", "modern", "classic"},
    "confidence": {"high", "medium", "low"},
    "filed_from": {"query", "task"},
    "lang": {"en", "zh", "mixed"},
    "kind": {
        "function_module", "bapi", "class", "method",
        "badi", "cds_view", "table", "structure",
    },
    "pitfall_severity": {"high", "medium", "low"},
}
```

- [ ] **Step 2: 写失败的测试**

Write to `skill/validators/tests/test_validate_frontmatter.py`:

```python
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
```

- [ ] **Step 3: 运行测试确认失败**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && python -m pytest validators/tests/test_validate_frontmatter.py -v
```

Expected: FAIL，`ModuleNotFoundError: No module named 'validators.validate_frontmatter'`。

- [ ] **Step 4: 实现 `validate_frontmatter.py`**

Write to `skill/validators/validate_frontmatter.py`:

```python
"""Validate a wiki page's frontmatter against its type schema.

Checks:
1. `type` field present and value is a known page type.
2. All required fields for that type are present.
3. Field values are the correct Python type.
4. Constrained-enum fields have allowed values.

Returns a list of error strings (empty if valid).
"""
from pathlib import Path
from typing import List
from validators.page_loader import load_page, PageParseError
from validators.schemas import SCHEMA_BY_TYPE, ENUM_VALUES


class FrontmatterError(Exception):
    pass


def _check_enum(fm: dict, field: str, allowed: set, errors: List[str]) -> None:
    if field in fm and fm[field] not in allowed:
        errors.append(
            f"field '{field}' has invalid value '{fm[field]}' "
            f"(allowed: {sorted(allowed)})"
        )


def validate_frontmatter(path: Path) -> List[str]:
    errors: List[str] = []
    try:
        fm, _ = load_page(path)
    except PageParseError as e:
        return [str(e)]

    page_type = fm.get("type")
    if page_type is None:
        return ["missing required field 'type'"]

    schema = SCHEMA_BY_TYPE.get(page_type)
    if schema is None:
        return [f"unknown_type '{page_type}' (allowed: {sorted(SCHEMA_BY_TYPE.keys())})"]

    for field, expected_type in schema:
        if field not in fm:
            errors.append(f"missing required field '{field}'")
            continue
        value = fm[field]
        # None is not a valid value for a required field (unless field is nullable — not modelled here)
        if value is None:
            errors.append(f"field '{field}' is null but required")
            continue
        if not isinstance(value, expected_type):
            errors.append(
                f"field '{field}' has wrong type "
                f"(got {type(value).__name__}, expected {expected_type})"
            )

    # Enum checks
    _check_enum(fm, "severity", ENUM_VALUES["severity"], errors)
    _check_enum(fm, "style", ENUM_VALUES["style"], errors)
    _check_enum(fm, "confidence", ENUM_VALUES["confidence"], errors)
    _check_enum(fm, "filed_from", ENUM_VALUES["filed_from"], errors)
    _check_enum(fm, "lang", ENUM_VALUES["lang"], errors)
    if page_type == "api":
        _check_enum(fm, "kind", ENUM_VALUES["kind"], errors)

    return errors
```

- [ ] **Step 5: 运行测试确认通过**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && python -m pytest validators/tests/test_validate_frontmatter.py -v
```

Expected: 6 passed。

- [ ] **Step 6: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add skill/validators/schemas.py skill/validators/validate_frontmatter.py skill/validators/tests/test_validate_frontmatter.py && \
git commit -m "feat(validators): add frontmatter schema validation for all 8 page types"
```

---

### Task 7: `validate_crossrefs.py` — 检查 `[[link]]` 闭合

**Files:**
- Create: `skill/validators/validate_crossrefs.py`
- Test: `skill/validators/tests/test_validate_crossrefs.py`

**目标：** 页面里出现的 `[[some-slug]]` 必须能在 wiki/ 下找到对应文件（`some-slug.md` 或某个 frontmatter `slug: some-slug` 的页面）。

- [ ] **Step 1: 写失败的测试**

Write to `skill/validators/tests/test_validate_crossrefs.py`:

```python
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
```

- [ ] **Step 2: 运行测试确认失败**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && python -m pytest validators/tests/test_validate_crossrefs.py -v
```

Expected: FAIL，`ModuleNotFoundError`。

- [ ] **Step 3: 实现 `validate_crossrefs.py`**

Write to `skill/validators/validate_crossrefs.py`:

```python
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
```

- [ ] **Step 4: 运行测试确认通过**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && python -m pytest validators/tests/test_validate_crossrefs.py -v
```

Expected: 4 passed。

- [ ] **Step 5: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add skill/validators/validate_crossrefs.py skill/validators/tests/test_validate_crossrefs.py && \
git commit -m "feat(validators): add wiki-link crossref resolution check"
```

---

### Task 8: `validate_extensions.py` — 空槽契约完整性 + `validate_ztokens.py` + `validate_release.py`

三个较小的校验合并成一个 task，共用一次 commit。

**Files:**
- Create: `skill/validators/validate_extensions.py`
- Create: `skill/validators/validate_ztokens.py`
- Create: `skill/validators/validate_release.py`
- Test: `skill/validators/tests/test_validate_extensions.py`
- Test: `skill/validators/tests/test_validate_ztokens.py`
- Test: `skill/validators/tests/test_validate_release.py`

- [ ] **Step 1: 写三个测试文件**

Write to `skill/validators/tests/test_validate_extensions.py`:

```python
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
```

Write to `skill/validators/tests/test_validate_ztokens.py`:

```python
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
```

Write to `skill/validators/tests/test_validate_release.py`:

```python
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
```

- [ ] **Step 2: 运行三个测试确认全部失败**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && python -m pytest validators/tests/test_validate_extensions.py validators/tests/test_validate_ztokens.py validators/tests/test_validate_release.py -v
```

Expected: 全部 FAIL，`ModuleNotFoundError`。

- [ ] **Step 3: 实现 `validate_extensions.py`**

Write to `skill/validators/validate_extensions.py`:

```python
"""Validate extension-point contract completeness.

Rules:
1. Every {{ext:KEY}} template placeholder in the body must have a matching
   entry in the frontmatter `extension_points` list.
2. Every entry in `extension_points` must be referenced by at least one
   {{ext:KEY}} in the body (declared-but-unused is an error too — avoids
   accumulating dead slots).
"""
from pathlib import Path
from typing import List, Set
import re
from validators.page_loader import load_page, PageParseError

_TEMPLATE_RE = re.compile(r"\{\{ext:([a-zA-Z0-9_]+)\}\}")


def _declared_keys(fm: dict) -> Set[str]:
    eps = fm.get("extension_points") or []
    keys: Set[str] = set()
    for ep in eps:
        if isinstance(ep, dict) and "key" in ep:
            keys.add(str(ep["key"]))
    return keys


def _used_keys(body: str) -> Set[str]:
    return set(_TEMPLATE_RE.findall(body))


def validate_extensions(path: Path) -> List[str]:
    errors: List[str] = []
    try:
        fm, body = load_page(path)
    except PageParseError as e:
        return [str(e)]

    declared = _declared_keys(fm)
    used = _used_keys(body)

    for u in used - declared:
        errors.append(f"body uses {{{{ext:{u}}}}} but not declared in extension_points")
    for d in declared - used:
        errors.append(f"extension_point '{d}' declared but not used in body")
    return errors
```

- [ ] **Step 4: 实现 `validate_ztokens.py`**

Write to `skill/validators/validate_ztokens.py`:

```python
"""Warn on customer-prefix identifiers (Z* / Y*) appearing as hard facts.

Whitelist:
- Inside a {{ext:...}} template block.
- On a line containing the marker "example, actual per customer" (Chinese or English).
"""
from pathlib import Path
from typing import List
import re
from validators.page_loader import load_page, PageParseError

_ZY_RE = re.compile(r"\b(Z[A-Z][A-Z0-9_]{1,30}|Y[A-Z][A-Z0-9_]{1,30})\b")
_EXAMPLE_MARKERS = [
    "example, actual per customer",
    "示例，实际以客户为准",
    "示例, 实际以客户为准",
]


def _line_is_example(line: str) -> bool:
    return any(marker in line for marker in _EXAMPLE_MARKERS)


def _strip_extension_blocks(text: str) -> str:
    return re.sub(r"\{\{ext:[^}]+\}\}", "", text)


def validate_ztokens(path: Path) -> List[str]:
    warnings: List[str] = []
    try:
        _, body = load_page(path)
    except PageParseError as e:
        return [str(e)]

    for lineno, line in enumerate(body.splitlines(), start=1):
        if _line_is_example(line):
            continue
        cleaned = _strip_extension_blocks(line)
        for m in _ZY_RE.finditer(cleaned):
            token = m.group(0)
            warnings.append(f"line {lineno}: suspicious customer-prefix token '{token}'")
    return warnings
```

- [ ] **Step 5: 实现 `validate_release.py`**

Write to `skill/validators/validate_release.py`:

```python
"""Ensure release_min is present for page types where AI code-gen needs it.

Applies to: snippet, api, language, pattern.
"""
from pathlib import Path
from typing import List
from validators.page_loader import load_page, PageParseError

_REQUIRES_RELEASE = {"snippet", "api", "language", "pattern"}


def validate_release(path: Path) -> List[str]:
    try:
        fm, _ = load_page(path)
    except PageParseError as e:
        return [str(e)]
    page_type = fm.get("type")
    if page_type not in _REQUIRES_RELEASE:
        return []
    if "release_min" not in fm or fm["release_min"] in (None, ""):
        return [f"page type '{page_type}' missing required field 'release_min'"]
    return []
```

- [ ] **Step 6: 运行三个测试确认全部通过**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && python -m pytest validators/tests/test_validate_extensions.py validators/tests/test_validate_ztokens.py validators/tests/test_validate_release.py -v
```

Expected: 全部 passed（3 + 4 + 3 = 10 passed）。

- [ ] **Step 7: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add skill/validators/validate_extensions.py skill/validators/validate_ztokens.py skill/validators/validate_release.py skill/validators/tests/test_validate_extensions.py skill/validators/tests/test_validate_ztokens.py skill/validators/tests/test_validate_release.py && \
git commit -m "feat(validators): add extension-slot / Z-prefix / release_min checks"
```

---

### Task 9: `run_all.py` — 汇总入口，扫描整个 wiki

**Files:**
- Create: `skill/validators/run_all.py`
- Test: `skill/validators/tests/test_run_all.py`

- [ ] **Step 1: 写失败的测试**

Write to `skill/validators/tests/test_run_all.py`:

```python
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
date_ingested: 2026-07-01
key_claims: []
extracted_identifiers_count: 0
pages_derived: "[[MARA]]"
confidence: high
---
Body.
""")
    result = run_all_validations(wiki)
    assert result == {}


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
```

- [ ] **Step 2: 运行测试确认失败**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && python -m pytest validators/tests/test_run_all.py -v
```

Expected: FAIL。

- [ ] **Step 3: 实现 `run_all.py`**

Write to `skill/validators/run_all.py`:

```python
"""Run all validators over a wiki directory.

Returns a dict: {relative_page_path: [error strings]}.
Empty dict = fully clean.

Also usable as a CLI: `python -m validators.run_all path/to/wiki`
"""
from pathlib import Path
from typing import Dict, List
import sys
from validators.validate_frontmatter import validate_frontmatter
from validators.validate_extensions import validate_extensions
from validators.validate_ztokens import validate_ztokens
from validators.validate_release import validate_release
from validators.validate_crossrefs import validate_crossrefs


def run_all_validations(wiki_root: Path) -> Dict[str, List[str]]:
    result: Dict[str, List[str]] = {}
    if not wiki_root.exists():
        return result

    for md in wiki_root.rglob("*.md"):
        errors: List[str] = []
        errors.extend(validate_frontmatter(md))
        errors.extend(validate_extensions(md))
        errors.extend(validate_ztokens(md))
        errors.extend(validate_release(md))
        if errors:
            rel = str(md.relative_to(wiki_root)).replace("\\", "/")
            result[rel] = errors

    # Crossrefs are cross-page; keyed under a synthetic entry
    crossref_errors = validate_crossrefs(wiki_root)
    if crossref_errors:
        result["__crossrefs__"] = crossref_errors

    return result


def _main():
    if len(sys.argv) != 2:
        print("Usage: python -m validators.run_all <wiki_root>", file=sys.stderr)
        sys.exit(2)
    root = Path(sys.argv[1])
    results = run_all_validations(root)
    if not results:
        print("OK: no errors.")
        sys.exit(0)
    for page, errs in results.items():
        print(f"\n{page}:")
        for e in errs:
            print(f"  - {e}")
    total = sum(len(v) for v in results.values())
    print(f"\nTotal: {total} error(s) across {len(results)} page(s).")
    sys.exit(1)


if __name__ == "__main__":
    _main()
```

- [ ] **Step 4: 运行测试确认通过**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && python -m pytest validators/tests/test_run_all.py -v
```

Expected: 3 passed。

- [ ] **Step 5: 全量跑一遍确认所有测试通过**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && python -m pytest -v
```

Expected: 全部 passed（累计约 25 个测试）。

- [ ] **Step 6: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add skill/validators/run_all.py skill/validators/tests/test_run_all.py && \
git commit -m "feat(validators): aggregate all checks in run_all.py + CLI entry"
```

---

**Part 2 结束。** 验证脚本层建立完成，8 类页面 schema 有可执行契约。继续 Part 3（CLAUDE.md 主体）请打开 `2026-07-01-abap-wiki-part3-claude-md.md`。
