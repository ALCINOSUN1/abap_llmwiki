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
