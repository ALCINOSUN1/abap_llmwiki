# 9wayWIKI ABAP AI Coding Wiki 实施计划 — Part 4（辅助文档 + 骨架校验）

> **接续：** Part 3 完成后进入本部分。任务编号 15–20。

**本 Part 目标：** 补齐面向人类的辅助文档（AGENT.md / purpose.md / README.md / tasks/task-flow.md / skill/README.md）+ 一次 skeleton 级 validator dry-run，确认空 wiki 上校验层跑通。

---

### Task 15: 创建 `AGENT.md`（极简入口）

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/AGENT.md`

- [ ] **Step 1: 写 AGENT.md**

Write to `AGENT.md`:

```markdown
# AGENT.md

极简入口。所有 agent 行为定义、工具目录、schema、orchestration 均在 `CLAUDE.md`。

- **主定义：** [CLAUDE.md](./CLAUDE.md)
- **项目宗旨：** [purpose.md](./purpose.md)
- **人类可读介绍：** [README.md](./README.md)
- **Task 生命周期：** [tasks/task-flow.md](./tasks/task-flow.md)
- **验证脚本：** [skill/README.md](./skill/README.md)

进入本仓库工作时，先读 `CLAUDE.md`。
```

- [ ] **Step 2: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add AGENT.md && \
git commit -m "docs: add AGENT.md minimal entry pointing to CLAUDE.md"
```

Expected: 一个 commit，包含 `AGENT.md`。

---

### Task 16: 创建 `purpose.md`（双语混合宗旨）

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/purpose.md`

- [ ] **Step 1: 写 purpose.md**

Write to `purpose.md`:

```markdown
# Purpose / 项目宗旨

## What / 是什么

9wayWIKI is an **LLM-native ABAP knowledge repository** designed as an **operations manual for AI coding agents**. Its primary consumer is another AI generating ABAP code; humans are the secondary consumer.

9wayWIKI 是一个 **LLM-native 的 ABAP 知识仓库**，本质是**给 AI coding agent 的操作手册**。主消费者是生成 ABAP 代码的 AI，人是辅消费者。

## Why / 为什么

Modern LLMs hallucinate on ABAP specifics: made-up FM names, wrong signatures, obsolete syntax, missing COMMIT WORK. Vanilla RAG over PDFs helps but does not enforce structure. 9wayWIKI provides **structured, cross-referenced, source-anchored** knowledge that an AI can **assemble** deterministically into its coding context.

主流 LLM 在 ABAP 细节上频繁幻觉：编造 FM 名、签名错误、过时语法、漏 COMMIT WORK。对 PDF 做朴素 RAG 有帮助但无结构。9wayWIKI 提供**结构化、交叉引用、源锚定**的知识，让 AI 能**确定性地**组装进自己的代码生成上下文。

## How / 怎么做

1. **Ingest** raw material (SAP docs, internal specs, ABAP source, dumps) → structured wiki pages with YAML frontmatter
2. **Anti-hallucination** — every hard fact (table name, FM signature, SAP Note, transaction code) must appear verbatim in `raw/` source
3. **Extension Points** — universal wiki + `{{ext:xxx}}` slots for customer-specific variables; customer data stays in consumer, never in wiki
4. **Assemble** — AI coding agent calls `assemble_context(coding_context)` and gets a fixed-schema JSON pack of rules, api signatures, snippets, pitfalls, all filtered by release/style and rendered with tenant context

## Scope / 范围

**In scope / 覆盖：**
- ABAP 语言构造、Open SQL、CDS、BAPI/FM、ALV、常见反模式
- 通用 SAP 标准对象签名（表/FM/BAPI/CDS）
- 与 release 相关的现代化替代（如 7.40 内联声明、字符串模板）

**Out of scope / 不覆盖：**
- 具体客户系统的表名/类名/自定义 BAPI（走 Extension Points 由消费端注入）
- Fiori / UI5 / non-ABAP 技术栈
- 项目管理、需求分析、非技术内容

## Consumer contract / 消费者契约

AI coding agent invokes:
```json
{
  "task": "生成物料主数据变更报表",
  "tenant_ctx": {
    "release_target": 7.52,
    "style": "modern",
    "extensions": {"logging_class": "ZCL_LOG"},
    "constraints": ["SELECT 必须走 CDS view"]
  },
  "identifiers_in_scope": ["MARA", "BAPI_MATERIAL_SAVEDATA"]
}
```

Wiki responds with structured JSON: `rules[]`, `api_signatures[]`, `snippets[]`, `pitfalls_to_avoid[]`, `extension_points_unfilled[]`, `conflicts[]`, `citations[]`.

## Non-goals / 明确不做

- No UI (wiki = markdown file tree, browse via IDE)
- No auto-ingest CI/CD (first release: manual orchestration only)
- No multi-user / permissions
- No Confluence bi-directional sync
- No code generation (wiki feeds another AI that generates code)
- No customer data storage / tenant directories / multi-tenant isolation
```

- [ ] **Step 2: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add purpose.md && \
git commit -m "docs: add purpose.md with bilingual mission statement"
```

Expected: 一个 commit，包含 `purpose.md`。

---

### Task 17: 创建 `README.md`（中文人类可读介绍）

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/README.md`

- [ ] **Step 1: 写 README.md**

Write to `README.md`:

```markdown
# 9wayWIKI

**给 AI 写 ABAP 代码用的知识仓库。**

## 快速开始

**你是 AI coding agent：**
1. 读 `CLAUDE.md` 了解工具目录与 orchestration
2. 调用 `assemble_context(coding_context)` 获取结构化知识包
3. 把知识包注入你的代码生成上下文

**你是人类开发者：**
1. 读 `purpose.md` 了解项目定位
2. 读 `wiki/index.md` 浏览已有内容
3. 用中文自然语言提问：`query "SELECT FOR ALL ENTRIES 什么时候会性能坍塌？"`

**你是 wiki 维护者：**
1. 把新素材放进 `raw/{sap_docs|internal_docs|abap_src|logs}/`
2. 执行 `ingest raw/xxx.pdf`
3. 定期跑 `lint` 检查一致性

## 目录导览

| 目录 | 用途 |
|---|---|
| `raw/` | 不可修改的原始素材（SAP 文档、内部规范、脱敏源码、dump） |
| `wiki/rules/` | MUST/SHOULD 规则，AI 自检用 |
| `wiki/snippets/` | 可粘贴骨架代码，含 `{{ext:xxx}}` 空槽 |
| `wiki/api/` | 精确签名（FM/BAPI/CDS/表） |
| `wiki/language/` | ABAP 语言构造用法与陷阱 |
| `wiki/patterns/` | 高阶多步组合模式 |
| `wiki/pitfalls/` | 具名反模式（诊断+修复） |
| `wiki/sources/` | 每个 ingest 的源摘要（可审计） |
| `wiki/syntheses/` | 跨源综合（query 或 task 落地） |
| `tasks/` | 开发任务（open→close→promote） |
| `skill/validators/` | Python 校验脚本 |
| `docs/superpowers/` | 设计规格与实施计划 |

## 核心哲学

1. **DRY** — 每个事实只在一处写，其余交叉引用
2. **反幻觉** — 硬事实（表/FM/CDS/事务码/SAP Note）必须逐字来源
3. **LLM-native** — 结构化 frontmatter 优先，散文次之
4. **英文骨架 + 中文肉** — 术语保英文，解释用中文
5. **通用 + 空槽** — wiki 不存客户数据，客户变量走 Extension Points

## 反幻觉硬规则（摘要）

- `api/` 签名的每个字段名/类型必须在 `identifiers.json` 找到
- `wiki/**` 里禁止出现具名 `Z*` / `Y*` 标识符（除非明确标注"示例"）
- 任何 `{{ext:xxx}}` 空槽必须在 frontmatter `extension_points` 声明
- `snippets/` `api/` `language/` `patterns/` 页必须有 `release_min`

详见 `CLAUDE.md` 第 6 节。

## 环境要求

- Python 3.10+
- `pip install pyyaml pytest`
- Windows Git Bash 或 Linux/macOS shell

## 常用命令

```bash
# 跑所有 validator
python -m validators.run_all wiki/

# 跑单类 validator
python -m validators.validate_frontmatter wiki/rules/
python -m validators.validate_crossrefs wiki/
python -m validators.validate_ztokens wiki/

# 单元测试
cd skill && pytest validators/tests/
```

## 版本

首版：2026-07-01（骨架 + seed content + 一个走通全流程的示例 task）
```

- [ ] **Step 2: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add README.md && \
git commit -m "docs: add Chinese README with quick-start and directory guide"
```

Expected: 一个 commit，包含 `README.md`。

---

### Task 18: 创建 `tasks/task-flow.md`（任务生命周期）

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/tasks/task-flow.md`

- [ ] **Step 1: 写 task-flow.md**

Write to `tasks/task-flow.md`:

```markdown
# Task Flow / 任务生命周期

**Task = 一次开发活动**（新功能 / bugfix / 性能优化 / 调查 / 重构）。 
任务在 `tasks/DEV-YYYY-MM-<slug>/` 下管理，独立于 wiki 权威层。

## 四态状态机

```
        open ──────► in-progress ──────► completed ──► [可选] promote
          │                │                  │
          └── abandoned ◄──┴──────────────────┘
```

| 状态 | 语义 | 可写 wiki？ | 可被 assemble/query 引用？ |
|---|---|---|---|
| `open` | 任务已开单，未开始 | ❌ | ❌ |
| `in-progress` | 有 evidence 累积中 | ❌ | ❌ |
| `completed` | 有 `outcome.md`，可能待 promote | ❌（写在 task 目录内） | ⚠️ 仅当有 promote 后引用其产物 |
| `abandoned` | 放弃，`outcome.md` 说明原因 | ❌ | ❌ |

**硬规则：** `open` / `in-progress` 的 task 内容不能进 wiki 权威层。

## 目录约束

```
tasks/DEV-YYYY-MM-<slug>/
├── task.md          # 任务定义（必需）
├── notes.md         # 调查/决策过程（追加式）
├── evidence/        # dump/trace/screenshot/code（仅 task 内可见）
└── outcome.md       # 关闭时必需，含 wiki_updates 字段
```

## `task.md` frontmatter 契约

```yaml
---
type: task
id: DEV-YYYY-MM-<slug>
title: "中文任务标题"
status: open | in-progress | completed | abandoned
opened: YYYY-MM-DD
closed: null | YYYY-MM-DD
kind: feature | bugfix | performance | investigation | refactor
release_target: 7.52
related_wiki: "[[api-page]], [[pattern-page]]"
---
```

## `outcome.md` frontmatter 契约

关闭 task 时强制字段：

```yaml
---
task: DEV-YYYY-MM-<slug>
status: completed | abandoned
closed: YYYY-MM-DD
wiki_updates:
  - {action: create, target: "wiki/rules/R-XXX-001", kind: rule}
  - {action: update, target: "wiki/api/MARA", kind: api}
  # OR：
  - {action: none, reason: "本次未产生可复用知识"}
verified_identifiers: ["MARA", "BAPI_MATERIAL_SAVEDATA"]
---
```

`close_task` 校验：
- `wiki_updates` 非空（至少一条 `action: none` 的兜底记录）
- 若含 `create` / `update`，promote 必须走 `write_pages` 硬校验

## Promote 流程

```
task completed
  → 决定哪些 evidence/notes 值得反哺 wiki
  → 起草目标页面草稿（在 task 目录内）
  → 调 promote_from_task(task, target_wiki_path, type)
  → write_pages 硬校验（api 签名字段、release_min、extension_points、Z/Y 前缀…）
  → 通过 → 页面写入 wiki/
  → outcome.md 追加实际 promote 记录
  → append_log
```

**Promote 不通过的常见原因：**
- api 签名字段缺 `identifiers.json` 支撑
- snippet 缺 `release_min`
- snippet 用了 `{{ext:xxx}}` 但没在 `extension_points` 声明
- 出现具名 `Z*` / `Y*` 无"示例"标注

## 客户数据隔离

**Task 里禁止出现真实客户数据。** 若 evidence 涉及客户系统：
- 前缀 `Z*` / `Y*` 一律脱敏（如 `ZFI_INV_HDR` → `Z<CUST>_INV_HDR` 或改用 extension point）
- 客户报文 / 日志 / dump 抹除公司名、系统 ID、用户名
- 若无法脱敏，evidence 只保留在本地，`.gitignore` 已挡住 `*.tenant.local.*`

## 示例

见 `tasks/DEV-2026-07-example/`（首版含一个走通 open→close→promote 的完整链路示例）。
```

- [ ] **Step 2: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add tasks/task-flow.md && \
git commit -m "docs: add task-flow.md defining task lifecycle and promote contract"
```

Expected: 一个 commit，包含 `tasks/task-flow.md`。

---

### Task 19: 创建 `skill/README.md` + `skill/list_raw_ingest_status.py`

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill/README.md`
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill/list_raw_ingest_status.py`

- [ ] **Step 1: 写 skill/README.md**

Write to `skill/README.md`:

```markdown
# skill/ — 复用脚本

本目录集中放置**agent 与人类都可复用**的辅助脚本。

## 结构

```
skill/
├── README.md                    # 本文件
├── list_raw_ingest_status.py    # 列出 raw/ 下每个源文件的 ingest 状态
└── validators/                  # 校验脚本（详见 validators/README 或 CLAUDE.md 第 8.E 节）
    ├── page_loader.py
    ├── schemas.py
    ├── validate_frontmatter.py
    ├── validate_crossrefs.py
    ├── validate_extensions.py
    ├── validate_ztokens.py
    ├── validate_release.py
    ├── run_all.py
    ├── requirements.txt
    ├── pytest.ini
    └── tests/
```

## 安装依赖

```bash
python -m pip install -r skill/validators/requirements.txt
```

## 常用调用

**列出 raw/ 素材的 ingest 状态：**
```bash
python skill/list_raw_ingest_status.py
```

**跑全部 validator：**
```bash
python -m validators.run_all wiki/
```

**跑单元测试：**
```bash
cd skill && pytest validators/tests/ -v
```

## 添加新脚本的约定

- 纯 Python 3.10+，只依赖 `requirements.txt` 里列出的包
- 每个脚本必须支持 `python -m` 或直接 `python skill/xxx.py` 调用
- 每个脚本必须有 module-level docstring 说明用途与输入输出
- 新增依赖必须同步更新 `validators/requirements.txt` 并在此文档提及
```

- [ ] **Step 2: 写 skill/list_raw_ingest_status.py**

Write to `skill/list_raw_ingest_status.py`:

```python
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
```

- [ ] **Step 3: 冒烟测试（空 raw/）**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
python skill/list_raw_ingest_status.py
```

Expected: 输出 `(no raw material yet — raw/ is empty except .gitkeep)`，退出码 0。

- [ ] **Step 4: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add skill/README.md skill/list_raw_ingest_status.py && \
git commit -m "feat: add skill/README and list_raw_ingest_status helper"
```

Expected: 一个 commit，包含两个文件。

---

### Task 20: Skeleton dry-run — 空 wiki 上跑全部 validator

**Files:** 无新增/修改（本 task 只跑校验）

**目的：** 确认 validator 层对"空但结构合法"的 wiki 输出零错误 —— 保证 Part 5/6 seed 内容失败时能确定 regression 来自 seed 而非骨架。

- [ ] **Step 1: 确认目录结构齐全**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
ls wiki/rules wiki/snippets wiki/api wiki/language wiki/patterns wiki/pitfalls wiki/sources wiki/syntheses
```

Expected: 每个子目录都存在（内容仅 `.gitkeep`）。

- [ ] **Step 2: 跑 run_all**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.run_all ../wiki/
```

Expected: 
- 退出码 0
- 输出类似 `[OK] frontmatter: 0 pages scanned, 0 errors`
- 每个 validator 的 0-page-0-error 汇总

如果任何 validator 报错，回到 Part 2 修复对应实现 —— 不要继续 Task 21。

- [ ] **Step 3: 跑 pytest**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
pytest validators/tests/ -v
```

Expected: 所有单元测试通过（Part 2 已实现的 test_page_loader / test_frontmatter / test_crossrefs / test_extensions / test_ztokens / test_release）。

- [ ] **Step 4: 追加 log**

Edit `wiki/log.md`，在文件末尾追加：

```markdown

## [2026-07-01] lint | skeleton dry-run 通过

- 骨架目录 + 顶层 index/log/overview 完成
- AGENT.md / purpose.md / README.md / tasks/task-flow.md 完成
- skill/README.md + list_raw_ingest_status.py 完成
- validators 层对空 wiki dry-run：0 errors
- pytest：所有单元测试通过
- 准备进入 Part 5（seed content）
```

- [ ] **Step 5: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add wiki/log.md && \
git commit -m "chore: log skeleton dry-run pass — validators green on empty wiki"
```

Expected: 一个 commit，只包含 `wiki/log.md`。

---

**Part 4 结束。** 辅助文档齐全，validator 骨架级绿。继续 Part 5（seed content：raw 素材 + sources 摘要 + 3 rules + 2 snippets + 2 api + 1 language + 1 pattern + 1 pitfall）请打开 `2026-07-01-abap-wiki-part5-seed-content.md`。
