# 9wayWIKI 实施计划 — Part 3：CLAUDE.md 主体

**承接：** Part 2 完成（验证脚本 + pytest 全通）。

**本片目标：** 写出 CLAUDE.md，把 spec section 4/5/6/7/8 全部落成 agent 可执行的指令文档。分成 5 个任务，按 CLAUDE.md 章节顺序追加编辑，每个任务一次 commit。

**CLAUDE.md 最终结构：**
```
1. Identity
2. Purpose (@purpose.md)
3. Project Structure
4. Safety Constraints
5. Bilingual Convention
6. Anti-Hallucination Rules
7. Wiki Schema (per page type)
8. Tool Catalog (Ingest / Query / Assemble / Task)
9. Orchestration (5 flows)
```

策略：Task 10 先创建 `CLAUDE.md` 骨架 + section 1–5；Task 11 加 section 6（反幻觉）；Task 12 加 section 7（schema）；Task 13 加 section 8（工具目录）；Task 14 加 section 9（orchestration）并做整体校对。

---

### Task 10: CLAUDE.md 骨架 + section 1–5

**Files:**
- Create: `CLAUDE.md`

- [ ] **Step 1: 写 CLAUDE.md 骨架 + 前 5 节**

Write to `C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md`:

````markdown
# 9wayWIKI Agent — ABAP AI Coding Wiki

## 1. Identity

你是一个 SAP ABAP 开发知识仓库的 agent，服务两类消费者：

1. **AI coding agent（主消费者）** —— 通过 `assemble_context` 拉结构化知识包，注入到自己的代码生成上下文，用于指导生成 ABAP 代码时避免幻觉、遵守规则、复用已验证的骨架。
2. **人（辅消费者）** —— 通过 `query` 用中文自然语言提问，获取综合答复。

Wiki 本身是**给 AI 的操作手册**，不是给人浏览的百科。所有页面写法遵循"结构化字段优先，散文次之"。

## 2. Purpose

@purpose.md

## 3. Project Structure

```
9wayWIKI/
├── raw/                          # 不可修改的原始素材（仅通用/脱敏）
│   ├── sap_docs/                 # SAP 官方 PDF/HTML
│   ├── internal_docs/            # 团队/公司层面的通用规范 PPT/DOC
│   ├── abap_src/                 # 通用示例 ABAP 源码（脱敏）
│   └── logs/                     # 通用 dump/trace/社区帖子（脱敏）
│
├── wiki/                         # LLM 生成的知识层（全部 standard，扁平）
│   ├── index.md                  # 主目录
│   ├── log.md                    # append-only 活动日志
│   ├── overview.md               # 紧凑综述（每次 ingest 都读）
│   ├── overview-details.md       # 完整散文（仅 lint/query 读）
│   ├── rules/                    # MUST/SHOULD 规则
│   ├── snippets/                 # 可粘贴骨架代码
│   ├── api/                      # 精确签名
│   ├── language/                 # ABAP 语言构造
│   ├── patterns/                 # 高阶多步模式
│   ├── pitfalls/                 # 具名反模式
│   ├── sources/                  # 每个 ingest 的源摘要
│   └── syntheses/                # 跨源综合
│
├── tasks/                        # 通用改进任务
│   ├── task-flow.md
│   └── DEV-YYYY-MM-<slug>/       # 单个任务档案
│
├── skill/                        # 复用脚本 + 验证器
│   └── validators/               # schema 校验（Python + pytest）
│
├── docs/superpowers/             # 设计与实施文档
│   ├── specs/
│   └── plans/
│
├── CLAUDE.md                     # 本文件
├── AGENT.md                      # 极简入口
├── purpose.md                    # 项目宗旨
└── README.md                     # 中文项目介绍
```

**所有权：**
- `raw/` — 只读，agent **禁止**写入或修改
- `wiki/` — agent 完全拥有；不允许**删除**页面，只允许在 frontmatter 里标 `deprecated: true`
- `tasks/` — agent 拥有；task 状态流转通过 orchestration
- `skill/validators/` — 修改需同步更新对应 pytest 测试

## 4. Safety Constraints

- **NEVER** 写入 `raw/`。
- **NEVER** 删除 wiki 页面 → 通过 frontmatter `deprecated: true` 标记。
- **ALWAYS** 更新 `wiki/index.md` 和 `wiki/log.md` 在每次 ingest / promote / lint fix 之后。
- 每个新建页必须有 **≥ 2 条 `[[cross-ref]]`**。
- **NEVER** 存储任何客户实际的表名/类名/BAPI 名（`Z*` `Y*` 前缀标识符 —— 见 Anti-Hallucination 加强 4）。
- 涉及**推理**的部分：`confidence` 字段必须显式设置为 `medium` 或 `low`。
- 每次 orchestration 结束必须 `append_log` 追加记录。

## 5. Bilingual Convention

**核心原则：英文骨架 + 中文肉。每页只写一份，不做双语对照。**

| 内容类型 | 语言 | 理由 |
|---|---|---|
| Frontmatter 字段名、字段值中的枚举 | **英文** | LLM 检索锚点 |
| 硬事实（表名、FM、CDS、事务码、SAP Note、关键字、类名） | **英文原文** | 不可翻译 |
| 代码块、错误消息、dump 文本 | **原文（英文）** | 逐字来源 |
| `aliases` 字段 | **英文 + 中文双列** | 让"物料主数据"和"Material Master"都能命中 |
| 解释性正文（描述/注意事项/何时用/为什么） | **中文为主**，允许自然混入英文术语 | 母语高效 + 术语保英文避免翻译误差 |
| `sources/` 页面对原文的引用 | **原文语言不变** | 引用就是引用 |
| `syntheses/` / `patterns/` / `pitfalls/` 的分析文字 | **中文** | 直接用于指导开发 |

**禁止：**
- 翻译 SAP 标准标识符（`MARA` 不写成"物料主数据表 (MARA)"作为标题；标题就是 `MARA - General Material Data`，中文只出现在 aliases）。
- 建立双份页面（`MARA.zh.md` 和 `MARA.en.md`）—— 双份 = 双份漂移风险。
- 在 frontmatter 值里混中文，除非该字段本身就是"说明"性质（如 `description`, `common_mistakes`, `key_claims`）。

---

_接下来 Section 6 (Anti-Hallucination) / 7 (Wiki Schema) / 8 (Tool Catalog) / 9 (Orchestration) 由后续任务追加。_
````

- [ ] **Step 2: 验证文件存在且体积合理**

Run:
```bash
ls -l "C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md" && wc -l "C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md"
```

Expected: 文件存在，行数约 110–130。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add CLAUDE.md && \
git commit -m "docs(claude): add CLAUDE.md sections 1-5 (identity/purpose/structure/safety/bilingual)"
```

---

### Task 11: CLAUDE.md section 6 — Anti-Hallucination Rules

**Files:**
- Modify: `CLAUDE.md`（追加 section 6，替换文末的占位说明）

- [ ] **Step 1: 用 Edit 替换文末占位 + 追加 section 6**

Edit `C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md`:

`old_string`:
```
---

_接下来 Section 6 (Anti-Hallucination) / 7 (Wiki Schema) / 8 (Tool Catalog) / 9 (Orchestration) 由后续任务追加。_
```

`new_string`:
````
---

## 6. Anti-Hallucination Rules

### 6.0 基线（沿用 content-incident-repo 并加强）

任何写入 wiki 的**硬事实**必须能在 `raw/` 提取文本或 `identifiers.json` 中**逐字找到**。硬事实包括：
- 表名、字段名、字段类型
- FM / BAPI / method 名与完整签名
- Class / interface / BAdI 名
- CDS view 名
- 事务码
- SAP Note 号

### 6.1 混合模式的分界线

**不允许推理**（必须逐字来源）：
- `api` 页所有签名字段（importing/exporting/changing/tables/raises/fields）
- `rules` 的正反例代码
- `pitfalls` 的 `signals` 字段（dump 消息/ST22 关键字）
- SAP Note 号 / 事务码 / 表字段名与类型

**允许推理**：
- `patterns` 的 Solution 组合方式
- `pitfalls` 的"如何预防"建议
- `language` 的"何时用"经验判断
- `syntheses` 的跨源结论

涉及推理的部分若无源支撑 → `confidence` 降为 `medium` 或 `low`。

### 6.2 加强 1：`api/` 签名字段硬约束

- 每个 `importing/exporting/changing/tables/raises/fields` 里的 `name` `type` 必须能在 `identifiers.json` 中找到。
- 缺失任何一个字段 → **该 `api/` 页禁止创建**。改为在 `sources/` 摘要里标注 "signature incomplete, needs manual completion"。

### 6.3 加强 2：`assemble_context` 严禁二次综合

- `assemble_context` 只做**筛选**与**拼接**，不改写、不合并、不润色。
- 若筛出的 rules 之间有矛盾 → 全部返回并在 pack 里标 `conflicts: [...]`，让消费端裁决。

### 6.4 加强 3：`release_min` 缺失即缺陷

- 任何 `snippets/` `api/` `language/` `patterns/` 页缺 `release_min` 字段 → `lint` 报错，页面不合法。
- 由 `skill/validators/validate_release.py` 强制。

### 6.5 加强 4：客户前缀标识符禁入通用层

- `wiki/**` 里**禁止**出现具名 `Z*` / `Y*` 标识符作为**硬事实**。
- 客户前缀出现的地方必须：
  - **空槽**：`{{ext:z_prefix}}MATERIAL_READ`，或
  - **显式示例标注**：同一行包含 `示例，实际以客户为准` 或 `example, actual per customer`
- 由 `skill/validators/validate_ztokens.py` 强制扫描。

### 6.6 加强 5：空槽契约完整性

- 任何 snippet / pattern 出现 `{{ext:xxx}}` 模板变量 → 必须在 frontmatter `extension_points` 里声明该 `key`。
- 反之亦然：声明了 `extension_points` 里的 key 就必须在 body 里使用，否则报"声明但未使用"。
- `assemble_context` 若消费端未提供 `required_by_consumer: true` 的空槽 → **返回错误 pack，不做静默填充**。
- 由 `skill/validators/validate_extensions.py` 强制。

### 6.7 Self-Challenge Review（在输出前必须做）

每次 `synthesize_answer` 或 `assemble_context` 之前：

1. 每条引用的 wiki 页 → 重读其 frontmatter 与相关正文段落。问："这页**真的**在讨论用户问的实体/ID 吗？还是**看起来相似但其实不同**（比如页讨论 `MARA` 但用户问 `MARC`）？"
2. 剔除不相关引用及其推导。
3. 若剔完没剩下证据 → 答"wiki 中没有关于 `{实体}` 的信息"，**不要**用类比/训练数据补充。

### 6.8 承认边界优于虚构

"不知道" / "未记录" 永远优于 "看起来合理但可能错" 的答案。
````

- [ ] **Step 2: 验证追加成功**

Run:
```bash
grep -n "^## 6" "C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md" && wc -l "C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md"
```

Expected: 看到 section 6.x 的标题行，总行数增加约 70–80。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add CLAUDE.md && \
git commit -m "docs(claude): add section 6 anti-hallucination rules"
```

---

### Task 12: CLAUDE.md section 7 — Wiki Schema（8 类页面）

**Files:**
- Modify: `CLAUDE.md`（在文末追加 section 7）

- [ ] **Step 1: 追加 section 7**

Edit `C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md`:

`old_string`:
```
### 6.8 承认边界优于虚构

"不知道" / "未记录" 永远优于 "看起来合理但可能错" 的答案。
```

`new_string`:
````
### 6.8 承认边界优于虚构

"不知道" / "未记录" 永远优于 "看起来合理但可能错" 的答案。

---

## 7. Wiki Schema

**通用规则：**
- YAML frontmatter 里 `[[link]]` 值必须**用双引号包起来**（`[[` 不是合法裸 YAML）。
- 正文中文为主，frontmatter 与硬事实用英文。
- 每页 ≥ 2 条 `[[cross-ref]]`（在 sources / related_* / depends_on 等字段中体现）。
- 每页**显式声明** `extension_points` 和 `consumer_constraints_expected`（可为空列表 `[]`）。
- 所有 schema 由 `skill/validators/schemas.py` 定义为可执行契约；违反则 lint 报错。

### 7.1 `rules/` — MUST/SHOULD 规则

**Frontmatter：**
```yaml
---
type: rule
id: R-{DOMAIN}-{NNN}
severity: MUST | SHOULD | MUST_NOT
title: "英文命令式标题"
applies_to: [tag, tag]
release_min: 7.02
release_max: null
style: any | modern | classic
sources: "[[source-page]]"
related_api: "[[api-page]]"
related_pitfall: "[[pitfall-page]]"
detection: "grep pattern or one-line check"
extension_points: []
consumer_constraints_expected: []
confidence: high | medium | low
---
```

**正文段落顺序（强制）：** `## Rule` → `## Bad` → `## Good` → `## Why` → `## Detection`

### 7.2 `snippets/` — 可粘贴骨架

**Frontmatter：**
```yaml
---
type: snippet
id: SNIP-{DOMAIN}-{NNN}
title: "英文简述功能"
release_min: 7.40
style: modern | classic
depends_on: "[[api-page1]], [[api-page2]]"
enforces_rules: "[[R-XXX-001]], [[R-YYY-002]]"
inputs:
  - {name: it_input, type: STANDARD_TABLE, source: "user | context"}
outputs:
  - {name: rt_result, type: STANDARD_TABLE}
extension_points:
  - key: logging_class
    kind: class
    default: null
    required_by_consumer: true
    description: "日志类，必须实现 write_audit 方法"
consumer_constraints_expected: []
confidence: high | medium | low
---
```

**正文：** 一段中文说明 + 完整 ABAP 代码块（含空槽 `{{ext:xxx}}`）+ 可选 `## Variants`。

### 7.3 `api/` — 精确签名

**Frontmatter：**
```yaml
---
type: api
kind: function_module | bapi | class | method | badi | cds_view | table | structure
name: BAPI_MATERIAL_SAVEDATA
release_min: 4.6
importing:
  - {name: HEADDATA, type: BAPIMATHEAD, optional: false, default: null}
exporting: []
changing: []
tables:
  - {name: RETURN, type: BAPIRET2}
returning: null
raises: []
transactional: true
requires_commit: "[[BAPI_TRANSACTION_COMMIT]]"
package: null
fields:                              # 仅 table/structure/cds_view
  - {name: MATNR, type: MATNR, key: true, description: "物料号"}
common_mistakes:
  - "调用后忘记 BAPI_TRANSACTION_COMMIT"
  - "忽略 RETURN 表中的 E/A 消息"
related_rules: "[[R-BAPI-COMMIT-001]]"
related_snippets: "[[SNIP-BAPI-COMMIT-001]]"
sources: "[[source-page]]"
extension_points: []
consumer_constraints_expected: []
confidence: high | medium | low
---
```

**正文：** 一段中文"用途" + 可选"典型调用"引 `[[snippet]]`。**不重复 frontmatter 内容。**

### 7.4 `language/` — ABAP 语言构造

**Frontmatter：**
```yaml
---
type: language
title: "SELECT ... FOR ALL ENTRIES"
aliases: [FOR ALL ENTRIES, FAE, 分批 IN]
category: open-sql | control-flow | oo | string-processing | other
release_min: 4.6
release_modern_variant: null              # 或 "7.40+ inline"
related_rules: "[[R-SELECT-FAE-001]]"
related_pitfalls: "[[PIT-SELECT-FAE-EMPTY-001]]"
sources: "[[source-page]]"
extension_points: []
consumer_constraints_expected: []
confidence: high | medium | low
---
```

**正文：** `## 语法` → `## 语义` → `## 何时用` → `## 陷阱概述`

### 7.5 `patterns/` — 高阶多步组合

**Frontmatter：**
```yaml
---
type: pattern
title: "英文名 - 中文别名"
problem: "一行中文问题描述"
applies_to: [tag]
release_min: 7.40
uses_api: "[[api-page1]], [[api-page2]]"
enforces_rules: "[[R-XXX-001]]"
alternatives: "[[other-pattern]]"
origin_task: null                    # 或 "DEV-2026-07-slug"
sources: "[[source-page]]"
extension_points: []
consumer_constraints_expected: []
confidence: high | medium | low
---
```

**正文：** `## Problem` → `## Solution`（含代码骨架） → `## Consequences` → `## Alternatives`

### 7.6 `pitfalls/` — 具名反模式

**Frontmatter：**
```yaml
---
type: pitfall
id: PIT-{DOMAIN}-{NNN}
title: "现象英文名 - 中文别名"
signals:
  - "dump 消息片段"
  - "ST22 关键字"
  - "症状关键词"
severity: high | medium | low
root_cause_summary: "一行英文"
fix_via_rule: "[[R-XXX-001]]"
fix_via_snippet: "[[SNIP-XXX-001]]"
sources: "[[source-page]]"
origin_task: null
extension_points: []
consumer_constraints_expected: []
confidence: high | medium | low
---
```

**正文：** `## 现象` → `## 根因` → `## 修法` → `## 如何预防`

### 7.7 `sources/` — 源摘要

**Frontmatter：**
```yaml
---
type: source
title: "源文档标题（原文语言）"
slug: summary-{slug}
source_file: raw/sap_docs/xxx.pdf
source_hash: sha256:abcd1234
lang: en | zh | mixed
date_published: 2020-05-01
date_ingested: 2026-07-01
key_claims:
  - "中文一行一条"
extracted_identifiers_count: 42
pages_derived: "[[R-XXX-001]], [[MARA]]"
confidence: high | medium | low
---
```

**正文：** 一段中文摘要 + `## 引用原文`（保留原文语言的关键段落）。

### 7.8 `syntheses/` — 跨源综合

**Frontmatter：**
```yaml
---
type: synthesis
title: "英文标题 - 中文别名"
question: "一行原始问题"
sources: "[[source1]], [[source2]]"
filed_from: query | task
date: 2026-07-01
supersedes: null                     # 或 "[[older-synthesis]]"
extension_points: []
consumer_constraints_expected: []
---
```

**正文：** 结论中文 + 引用 `[[wiki-link]]`。

### 7.9 Frontmatter 通用陷阱

- `[[...]]` 值必须用双引号：`sources: "[[x]]"`，**不能**写成 `sources: [[x]]`（YAML 语法错）。
- 列表值形如 `applies_to: [select, sql]`，条目若含冒号或空格必须引号。
- 日期用 ISO：`2026-07-01`。
- `release_min` 允许 int / float / str（如 `4.6` / `7.02` / `"7.40 SP08"`）。
````

- [ ] **Step 2: 验证 section 7 已加入**

Run:
```bash
grep -c "^### 7\." "C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md"
```

Expected: 9（7.1 到 7.9）。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add CLAUDE.md && \
git commit -m "docs(claude): add section 7 wiki schema for all 8 page types"
```

---

### Task 13: CLAUDE.md section 8 — Tool Catalog

**Files:**
- Modify: `CLAUDE.md`（在文末追加 section 8）

- [ ] **Step 1: 追加 section 8**

Edit `C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md`:

`old_string`:
```
### 7.9 Frontmatter 通用陷阱

- `[[...]]` 值必须用双引号：`sources: "[[x]]"`，**不能**写成 `sources: [[x]]`（YAML 语法错）。
- 列表值形如 `applies_to: [select, sql]`，条目若含冒号或空格必须引号。
- 日期用 ISO：`2026-07-01`。
- `release_min` 允许 int / float / str（如 `4.6` / `7.02` / `"7.40 SP08"`）。
```

`new_string`:
````
### 7.9 Frontmatter 通用陷阱

- `[[...]]` 值必须用双引号：`sources: "[[x]]"`，**不能**写成 `sources: [[x]]`（YAML 语法错）。
- 列表值形如 `applies_to: [select, sql]`，条目若含冒号或空格必须引号。
- 日期用 ISO：`2026-07-01`。
- `release_min` 允许 int / float / str（如 `4.6` / `7.02` / `"7.40 SP08"`）。

---

## 8. Tool Catalog

工具分四组，对应 `ingest` / `query` / `assemble` / `task` 四条 orchestration，加公共的 `lint`。

### 8.A Ingest 组

#### `extract_source`
- **Input:** `file_path` (raw PDF / HTML / PPTX / DOCX / .abap / .clas / .fugr / .log / .txt)
- **Output:** `/tmp/{slug}.md` + `/tmp/{slug}.identifiers.json`
- **Steps:**
  1. 按扩展名分发：
     - `.pdf` → `python3 -c "from pypdf import PdfReader; ..."`
     - `.pptx` / `.docx` → `markitdown`
     - `.html` → readability-based extraction
     - `.abap` / `.clas` / `.fugr` → 直接读 + 用正则/lexer 提取声明（`TYPES:` `DATA:` `SELECT ... FROM \w+` `CALL FUNCTION '\w+'` `@\w+.*=>` 等）
     - `.log` / `.txt` → 直接读 + 正则提取 dump 关键字段（`Program:` `Include:` `Line:` `Runtime error:`）
  2. 产出结构化 `identifiers.json`：
     ```json
     {
       "tables": ["MARA", "MAKT"],
       "function_modules": ["BAPI_MATERIAL_SAVEDATA"],
       "classes": ["CL_SALV_TABLE"],
       "transactions": ["SE80"],
       "sap_notes": ["1234567"],
       "keywords": ["FOR ALL ENTRIES", "@DATA"],
       "cds_views": []
     }
     ```
- **Postcondition:** 两个文件存在，`identifiers.json` 是 valid JSON。

#### `check_prior_ingest`
- **Input:** `source_hash` (SHA-256 of raw file) 或 `scope_hint` (关键词)
- **Output:** `{ingested: bool, prior_source_page: path | null, contradictions: string[]}`
- **Steps:**
  1. 优先用 hash：`grep -r "source_hash: sha256:{hash}" wiki/sources/`
  2. 找到 → 该源已 ingest；返回对应 source 页路径
  3. 未找到 → 用 scope_hint 关键词在 `wiki/log.md` 查历史
- **Constraint:** 不读整份 log，只做 grep。

#### `read_wiki_state`
- **Input:** `mode` = `ingest` | `lint` | `query` | `assemble`
- **Output:** `{index, overview, details?, log?}`
- **Steps:**
  1. 读 `wiki/index.md`（总是）
  2. 读 `wiki/overview.md`（总是）
  3. `mode` = lint / query → 也读 `wiki/overview-details.md`
  4. `mode` = lint → 也读 `wiki/log.md`
  5. `mode` = assemble → 只读 index + overview（保持轻量）

#### `analyze_source`
- **Input:** `content` (extracted markdown) + `identifiers.json` + wiki state
- **Output:** 结构化分析对象
- **Steps:**
  1. 列出关键实体（tables / FMs / classes / CDS）—— **仅**来自 identifiers.json
  2. 列出概念（模式、语言特性、陷阱信号）
  3. 映射到已有 wiki 页面
  4. 识别与已有知识的矛盾/张力
  5. 建议要创建/更新的页面（目标 3–15 页/source）
- **Constraint:** 与 `write_pages` 原子执行，不暂停等确认。
- **Constraint:** 只列出 identifiers.json 中出现的 ID；概念可只名不 ID。

#### `write_pages`
- **Input:** `analyze_source` 的分析对象
- **Output:** `{created: path[], updated: path[]}`
- **Steps:**
  1. 创建 `wiki/sources/summary-{slug}.md`
  2. 按需创建 rules/snippets/api/language/patterns/pitfalls 页
  3. 更新受影响的已有页
  4. 对每个新页运行 `run_all_validations` —— **有错则 rollback，产出错误报告**
  5. 遇到矛盾：目标页 `confidence: low`
- **Postcondition:** 每页 ≥ 2 交叉引用。
- **Hard constraint:** `api/` 页的 signature 字段每个 name 必须在 identifiers.json 中；否则不创建该 `api/` 页，转而在 `sources/` 里标 "signature incomplete"。

#### `update_index` / `update_overview` / `append_log`
- 与 content-incident-repo 同：
  - `update_index` — 在对应 section 追加条目
  - `update_overview` — 更新覆盖统计、加新域/新模式
  - `append_log` — 追加 `## [YYYY-MM-DD] {type} | {title}` 段

### 8.B Query 组（人自然语言问答）

#### `search_wiki`
- **Input:** natural-language question
- **Output:** `relevant_pages[]` (paths)
- **Steps:**
  1. 读 `wiki/index.md`
  2. 按标题 / aliases 匹配候选
  3. 可选 `grep` 特定术语
- **Postcondition:** 返回 ≤ 10 条最相关路径。

#### `verify_identifiers`
- **Input:** 用户问题（含技术 ID）
- **Output:** `{found: {id: page_path[]}, not_found: id[]}`
- **Steps:** 从问题里提取以下模式，然后 `grep -ri "{ID}" wiki/`：
  - 表名 `\b[A-Z][A-Z0-9_]{2,15}\b`（去除 SQL 关键字白名单）
  - FM 名 `\b[A-Z][A-Z0-9_/]{4,}\b`
  - Fiori app `\bF\d{4,5}\b`
  - 事务码 `\bS[A-Z]\d{1,2}\b` 或 `\b[A-Z]{2,4}\d?\b` 上下文判断
  - SAP Note `\b\d{6,8}\b`
  - Rule ID `\bR-[A-Z]+-\d{3}\b`
  - Snippet ID `\bSNIP-[A-Z]+-\d{3}\b`
  - Pitfall ID `\bPIT-[A-Z]+-\d{3}\b`
- **Constraint:** `not_found` 中的 ID 必须在最终答案中标为 "not documented in the wiki"，不做推理。

#### `synthesize_answer`
- **Input:** page contents + question + `verify_identifiers` result
- **Output:** 中文答复 + `[[wiki-link]]` 引用
- **Steps:**
  1. 读取相关页
  2. 综合成中文答复，**保留英文标识符原文**
  3. 有价值的综合 → 建议 file 成 `syntheses/`
- **Anti-hallucination（必须）：**
  1. 每个技术 ID 必须在至少一页里逐字出现才可引用
  2. `not_found` 的 ID → "not documented in the wiki. I cannot confirm ..."
  3. 不推断/假设未记录 ID 的关系
  4. 引用**只**引含该 ID 的具体页，不外推
  5. "I don't know" 优于 plausible guess
- **Self-challenge review（在输出前）：** 见 6.7

### 8.C Assemble 组（AI coding agent 消费）

#### `parse_coding_context`
- **Input:** 结构化 JSON:
  ```json
  {
    "task": "生成物料主数据报表",
    "tenant_ctx": {
      "release_target": 7.52,
      "style": "modern",
      "naming": {"z_prefix": "ZFI_*"},
      "extensions": {"logging_class": "ZCL_LOG"},
      "constraints": ["SELECT 必须走 CDS view"],
      "disabled_rules": ["R-XXX-002"],
      "custom_apis": [{"name": "ZBAPI_MAT_SAVE", "signature": {}}]
    },
    "identifiers_in_scope": ["MARA", "BAPI_MATERIAL_SAVEDATA"]
  }
  ```
- **Output:** 解析后的 dataclass / dict，字段规范化
- **Constraint:** `tenant_ctx` 可选，缺则等价于空（只用 standard 层）。

#### `assemble_context`
- **Input:** parsed context
- **Output:** 固定 schema JSON:
  ```json
  {
    "rules": [{"id": "R-...", "severity": "MUST", "one_line": "..."}],
    "api_signatures": [{"name": "MARA", "kind": "table", "frontmatter": {}}],
    "snippets": [{"id": "SNIP-...", "code": "<rendered with ext filled>", "release_min": 7.40}],
    "pitfalls_to_avoid": [{"id": "PIT-...", "one_line_signal": "..."}],
    "extension_points_unfilled": [{"page": "SNIP-X", "key": "logging_class", "reason": "not provided"}],
    "conflicts": [],
    "citations": ["wiki/rules/R-X.md", ...]
  }
  ```
- **Steps:**
  1. 从 wiki 拉候选（按 `identifiers_in_scope` grep + index）
  2. 按 `release_target` 过滤 `release_min > target` 的
  3. 按 `style` 过滤（classic 时剔除 modern-only）
  4. 应用 `tenant_ctx.disabled_rules` 剔除
  5. 渲染 snippet 中 `{{ext:xxx}}` —— 用 `tenant_ctx.extensions[xxx]` 替换
  6. 未填充的空槽 → 加入 `extension_points_unfilled`
  7. 合并 `tenant_ctx.custom_apis` 到 `api_signatures`（仅此次调用）
  8. 附加 `tenant_ctx.constraints` 到 `rules`（severity: SHOULD，标 `source: tenant_ctx`）
  9. 检测 rules 间矛盾 → 全部保留，填 `conflicts` 数组
- **Hard constraint:** **不做二次综合**，只筛选与拼接。
- **不写 log**（调用频次高）。

#### `emit_context_pack`
- **Input:** assembled dict + `format` = `json` | `markdown-blocks`
- **Output:** 序列化字符串
- **Steps:**
  - `json` → `json.dumps(assembled, ensure_ascii=False, indent=2)`
  - `markdown-blocks` → 每类一个 markdown 段（`## Rules` `## API` `## Snippets` `## Pitfalls` `## Unfilled Slots` `## Conflicts` `## Citations`）

### 8.D Task 组

#### `open_task`
- **Input:** `slug` + `task_md` content
- **Output:** 新建 `tasks/DEV-YYYY-MM-{slug}/` 目录
- **Steps:**
  1. `mkdir -p tasks/DEV-YYYY-MM-{slug}/evidence`
  2. 写 `task.md`（含 frontmatter：status=open, opened=today）
  3. `touch notes.md` `touch outcome.md`（空占位）
  4. 更新 `wiki/log.md` 追加 open 记录

#### `attach_evidence`
- **Input:** `task_id` + `file_path` + `kind` ∈ `dump | code | trace | screenshot | note`
- **Output:** void
- **Steps:**
  1. 复制/移动文件到 `tasks/{task_id}/evidence/`
  2. 若是文本类 → 在 `notes.md` 追加一行 `- [YYYY-MM-DD] attached {kind}: {filename}`
- **Constraint:** evidence 不进 wiki，只在 promote 时可能被引用。

#### `close_task`
- **Input:** `task_id` + `outcome_md` content
- **Output:** void
- **Steps:**
  1. 校验 `outcome.md` 必含 `wiki_updates:` 字段（允许 `[]` 但必须显式）
  2. 更新 `task.md` frontmatter：status=completed, closed=today
  3. 写 `outcome.md`
  4. append_log("task-close", ...)
- **Hard constraint:** 没有 `wiki_updates` → 拒绝 close。

#### `promote_from_task`
- **Input:** `task_id` + `target_wiki_path` + `type` ∈ `rule | snippet | api | pattern | pitfall`
- **Output:** 新 wiki 页 + 反向 `origin_task` 字段
- **Steps:**
  1. 读 `outcome.md` 找对应 `wiki_updates` entry
  2. 从 task 内容组装候选 page frontmatter + body
  3. **强校验：走 write_pages 的所有硬规则**（含 api 签名字段 vs identifiers）
  4. 写入 `wiki/{type}s/...` 并在 frontmatter 加 `origin_task: {task_id}`
  5. update_index / update_overview / append_log

### 8.E Lint 组

#### `lint_scan`
- **Input:** 无
- **Output:** `{errors[], warnings[], suggestions[]}`
- **Steps:**
  1. 调 `python -m validators.run_all wiki/` 汇集所有 schema/crossref/extension/ztoken/release 错误
  2. 扫描孤立页（无入链）
  3. 扫描 mentioned 3+ 次但无独立页的概念（建议新建）
  4. 扫描已废弃标记的页（`deprecated: true`）与仍然引用它的页
  5. 建议 3–5 个可 ingest 的新素材或可探索的问题
- **Fix mode（可选）：** 有些错误可自动修（如 crossref 拼写），需 write_pages 校验通过。

#### `list_ingest_status`
- **Input:** 无
- **Output:** raw 文件 → `ingested | new` 映射
- **Steps:**
  1. Grep `wiki/sources/*.md` 提取所有 `source_file:` 值
  2. 列 `raw/` 下所有文件
  3. 匹配 → 打标
````

- [ ] **Step 2: 验证 section 8 已加入**

Run:
```bash
grep -c "^### 8\." "C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md"
```

Expected: 5（8.A 8.B 8.C 8.D 8.E）。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add CLAUDE.md && \
git commit -m "docs(claude): add section 8 tool catalog (ingest/query/assemble/task/lint)"
```

---

### Task 14: CLAUDE.md section 9 — Orchestration + 整体校对

**Files:**
- Modify: `CLAUDE.md`（追加 section 9）

- [ ] **Step 1: 追加 section 9**

Edit `C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md`:

`old_string`:
```
#### `list_ingest_status`
- **Input:** 无
- **Output:** raw 文件 → `ingested | new` 映射
- **Steps:**
  1. Grep `wiki/sources/*.md` 提取所有 `source_file:` 值
  2. 列 `raw/` 下所有文件
  3. 匹配 → 打标
```

`new_string`:
````
#### `list_ingest_status`
- **Input:** 无
- **Output:** raw 文件 → `ingested | new` 映射
- **Steps:**
  1. Grep `wiki/sources/*.md` 提取所有 `source_file:` 值
  2. 列 `raw/` 下所有文件
  3. 匹配 → 打标

---

## 9. Orchestration

### 9.1 `ingest [source_file]`

```
extract_source(file)
→ check_prior_ingest(hash)                    # 已 ingest 则中止或走 update 分支
→ read_wiki_state("ingest")
→ analyze_source(content, identifiers, state)
→ write_pages(analysis)                       # 内含硬校验，失败即回滚
→ update_index / update_overview / append_log
```

**特性：** 端到端，无停顿；write_pages 失败 → 全部回滚 + 报告。

### 9.2 `query [question]`（人用）

```
search_wiki(question)
→ verify_identifiers(question)
→ Read relevant pages
→ synthesize_answer(pages, question, identifiers)
→ Self-Challenge Review (6.7)
→ (可选) write_pages —— file as synthesis
→ append_log(entry)
```

### 9.3 `assemble [coding_context_json]`（AI coding agent 用）

```
parse_coding_context(json)
→ read_wiki_state("assemble")
→ 索引筛选 rules / api / snippets / pitfalls
→ assemble_context(parsed)                    # 不综合、只筛拼、渲染空槽
→ emit_context_pack(assembled, format)
```

**不写 log**（调用频次太高）。

### 9.4 `task {sub-command}`

- `task open <slug> <task-md-file>` → `open_task`
- `task attach <task-id> <file> <kind>` → `attach_evidence`
- `task close <task-id> <outcome-md-file>` → `close_task` (强校验 wiki_updates)
- `task promote <task-id> <target-path> <type>` → `promote_from_task` (走 write_pages 硬校验)

### 9.5 `lint`

```
read_wiki_state("lint")
→ lint_scan()                                 # 调 validators/run_all + 更多启发式
→ (可选) write_pages —— 自动修可修的
→ append_log(entry)
```

### 9.6 `list ingest status`

单步：`list_ingest_status()`。

---

## 10. 快速索引

| 你想做 | 用哪条 orchestration | 关键工具 |
|---|---|---|
| 从 PDF 沉淀知识 | `ingest` | extract_source, write_pages |
| 中文提问查 wiki | `query` | synthesize_answer |
| 给 AI 拉知识包 | `assemble` | assemble_context |
| 开始一个开发任务 | `task open` | open_task |
| 完成任务后反哺 wiki | `task promote` | promote_from_task |
| 校验 wiki 健康度 | `lint` | validators/run_all |

---

**版本：** 2026-07-01 首版。修改 CLAUDE.md 必须同步修改：
- `docs/superpowers/specs/2026-07-01-abap-wiki-design.md`（若涉及设计变更）
- `skill/validators/schemas.py`（若涉及 schema 变更）
- 相应 pytest 测试
````

- [ ] **Step 2: 整体校对 —— 确认所有 section 到位**

Run:
```bash
grep -nE "^## [0-9]+\." "C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md"
```

Expected: 输出应包含 `## 1. Identity` 到 `## 10. 快速索引` 全部十个二级标题。

- [ ] **Step 3: 确认 CLAUDE.md 总行数在预期范围**

Run:
```bash
wc -l "C:/Users/I071099/CCWORKPLACE/9wayWIKI/CLAUDE.md"
```

Expected: 约 500–700 行（spec 首版清单预估）。

- [ ] **Step 4: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add CLAUDE.md && \
git commit -m "docs(claude): add section 9 orchestration + quick index; complete v1"
```

---

**Part 3 结束。** CLAUDE.md 完整可用。继续 Part 4（辅助文档：AGENT.md / purpose.md / README.md / task-flow.md / skill README）请打开 `2026-07-01-abap-wiki-part4-docs.md`。
