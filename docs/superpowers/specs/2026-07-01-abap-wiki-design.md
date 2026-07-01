# ABAP AI Coding Wiki — 设计规格

**日期**：2026-07-01
**状态**：设计定稿，待实施计划
**基线参考**：`https://github.tools.sap/s4-cfnd-int/content-incident-repo`

---

## 1. 系统总览

一个 **LLM-native 的 ABAP 知识仓库**，本质是**给 AI coding agent 的操作手册**：AI 在生成 ABAP 代码前，从这里检索到相关规则、精确 API 签名、可粘贴骨架、陷阱警告，以此指导代码生成、避免幻觉、提升质量。

**双消费者：**
1. **AI coding agent**（主消费者）—— 通过 `assemble_context` 拉结构化知识包，注入到自己的代码生成上下文
2. **人**（辅消费者）—— 通过 `query` 用中文自然语言提问，获取综合答复

**核心哲学（沿用 content-incident-repo）：**
- 每个事实只在一处 + 交叉引用（DRY）
- 硬事实必须逐字来源（反幻觉硬规则）
- LLM-native 页面写法（结构化字段优先，散文次之）

**核心新增（相对源项目）：**
- 页面分类按 ABAP 心智地图重构（`rules` / `snippets` / `api` / `language` / `patterns` / `pitfalls`）
- 中文为主的双语策略（英文骨架 + 中文肉）
- **客户可插入设计（Extension Points）**：wiki 保持扁平通用，凡涉及"客户会不同"处用命名空槽，客户数据留在消费端

---

## 2. 目录结构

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
│   ├── overview.md               # 紧凑综述（rules 总数、api 覆盖、snippet 目录）
│   ├── overview-details.md       # 完整散文（lint/query 才读）
│   ├── rules/                    # MUST/SHOULD 规则，AI 自检用
│   ├── snippets/                 # 可粘贴骨架代码
│   ├── api/                      # 精确签名（FM / BAPI / class / CDS / 表）
│   ├── language/                 # ABAP 语言构造用法与陷阱
│   ├── patterns/                 # 高阶多步模式
│   ├── pitfalls/                 # 具名反模式（诊断+修复）
│   ├── sources/                  # 每个 ingest 的源摘要（可审计性）
│   └── syntheses/                # 跨源综合（filed from query 或 task promote）
│
├── tasks/                        # 通用改进任务（客户任务不进这里）
│   ├── task-flow.md
│   └── DEV-YYYY-MM-<slug>/
│       ├── task.md
│       ├── evidence/
│       ├── notes.md
│       └── outcome.md
│
├── skill/                        # 复用脚本
├── CLAUDE.md                     # agent 定义（工具目录 + orchestration + schema）
├── AGENT.md                      # 极简入口，指向 CLAUDE.md
├── purpose.md                    # 项目宗旨
└── README.md                     # 人类可读的项目说明
```

---

## 3. 双语策略：英文骨架 + 中文肉

| 内容类型 | 语言 | 理由 |
|---|---|---|
| Frontmatter（title, aliases, tags, key_claims） | 英文 | LLM 检索锚点，与 SAP 官方术语对齐 |
| 硬事实（表名、FM、CDS、事务码、SAP Note、关键字、类名） | 英文原文 | 不可翻译（反幻觉规则） |
| 代码块、错误消息、dump 文本 | 原文（英文） | 逐字来源 |
| `aliases` 字段 | 同时列英文常见叫法和中文常见叫法 | 让"物料主数据"和"Material Master"都能命中 `MARA` 页 |
| 解释性正文（描述、注意事项、何时用、为什么） | 中文为主，允许自然混入英文术语 | 母语高效 + 术语保英文避免翻译误差 |
| `sources/` 页面的原文引用 | 原文语言不变 | 引用就是引用 |
| `syntheses/` / `patterns/` / `pitfalls/` 的分析 | 中文 | 直接用于指导开发 |

**每页只写一份**，不做双语对照、不做双份页面。理由：双份内容 = 双份维护 + 双份漂移风险。

---

## 4. 反幻觉规则

### 基线（沿用源项目并加强）

任何写入 wiki 的**硬事实**必须能在 `raw/` 提取文本或 `identifiers.json` 中**逐字找到**。硬事实包括：
- 表名、字段名、字段类型
- FM / BAPI / method 名与完整签名
- Class / interface / BAdI 名
- CDS view 名
- 事务码
- SAP Note 号

**分界（混合模式）：**
- **不允许推理**：`api` 签名字段 / `rules` 的正反例代码 / `pitfalls` 的 dump signals / SAP Note 号 / 事务码 / 表字段名与类型
- **允许推理**：`patterns` 的 Solution 组合方式 / `pitfalls` 的"如何预防"建议 / `language` 的"何时用"经验判断 / `syntheses` 的跨源结论
- 涉及推理的部分若无源支撑，页面 `confidence` 降为 `medium` 或 `low`

### 加强 1：`api/` 页签名字段是硬约束的最高等级
- `importing/exporting/changing/tables/raises/fields` 里每个 `name` `type` 必须能在 `identifiers.json` 里找到
- 缺失一个字段 → 该 `api/` 页禁止创建，转而写 `sources/` 摘要标注"签名不全，需人工补录"

### 加强 2：`assemble_context` 严禁二次综合
- 只做筛选与拼接，不改写、不合并、不润色
- 若筛出的 rules 之间有矛盾 → 全部返回并在 pack 里标 `conflicts: [...]`

### 加强 3：`release_min` 缺失即缺陷
- 任何 `snippets/` `api/` `language/` `patterns/` 页缺 `release_min` 字段 → `lint` 标为错误

### 加强 4：客户前缀标识符禁入通用层
- `wiki/**` 里禁止出现具名 `Z*` / `Y*` 标识符作为硬事实
- 所有客户前缀出现的地方必须是**空槽** `{{ext:z_prefix}}` 或明确标注"示例，实际以客户为准"
- `lint` 强制扫描 `\bZ[A-Z_]+\b` `\bY[A-Z_]+\b` 并标为可疑

### 加强 5：空槽契约完整性
- 任何 snippet / pattern 出现 `{{ext:xxx}}` 模板变量 → 必须在 frontmatter `extension_points` 里声明该 key
- `assemble_context` 若消费端未提供 `required_by_consumer: true` 的空槽 → 返回错误 pack，不做静默填充

---

## 5. 客户可插入设计（Extension Points）

### 核心思想

Wiki 保持**扁平通用**，不预置 tenant 目录，不存客户数据。 
但对"会因客户不同而不同的事实"，wiki 必须**显式标出变量点**（空槽），而不是隐藏假设。

**每条内容必须自问：**
- 这个事实**所有 ABAP 系统都成立**吗？→ 写死
- 依赖客户环境（日志类/UOW/命名前缀/是否走 CDS）？→ **不能写死**，标为空槽

### 空槽（Extension Points）语法

通用 snippet 里的可变部分用命名占位符：

```abap
DATA(lo_logger) = {{ext:logging_class}}=>get( ).
lo_logger->write_audit( ... ).
```

Frontmatter 声明：

```yaml
extension_points:
  - key: logging_class
    kind: class
    default: null
    required_by_consumer: true
    description: "日志类，客户系统必须实现 write_audit 方法"
```

### 客户上下文对象（Tenant Context）

`assemble_context` 的输入契约必须支持消费端注入客户环境：

```json
{
  "task": "生成物料主数据报表",
  "tenant_ctx": {
    "release_target": 7.52,
    "style": "modern",
    "naming": {"z_prefix": "ZFI_*"},
    "extensions": {
      "logging_class": "ZCL_LOG",
      "error_handler": "ZIF_ERR"
    },
    "constraints": [
      "SELECT 必须走 CDS view"
    ],
    "disabled_rules": ["R-XXX-002"],
    "custom_apis": [
      {"name": "ZBAPI_MAT_SAVE", "signature": {"...": "..."}}
    ]
  },
  "identifiers_in_scope": ["MARA", "BAPI_MATERIAL_SAVEDATA"]
}
```

**assemble 合并算法：**
1. 从 wiki 拉候选（rules / api / snippets / pitfalls）
2. 应用 `tenant_ctx.disabled_rules` 剔除
3. 用 `tenant_ctx.extensions` 渲染 snippet 空槽
4. 把 `tenant_ctx.custom_apis` 合并进 api_signatures（临时的、仅此次调用有效）
5. 附加 `tenant_ctx.constraints` 到 rules 列表

**关键属性**：客户数据完全在消费端管理，wiki 只提供空槽定义 + 合并算法。

### 明确排除（防 scope 蔓延）
- 不存储任何客户实际的表名/类名/BAPI 名
- 不接收任何客户内部文档进 `raw/`
- 不设 tenant 目录
- 不做多客户隔离机制

### 未来演进路径（设计上留门，本版不做）
若将来接入客户特化：
- 加 `wiki/tenants/{X}/` 分区（结构与顶层平行）
- `extension_points` 默认值改成从 tenant profile 拉
- `assemble_context` 增加 tenant 合并层
- 现有 wiki 内容无需重写

---

## 6. Wiki Schema — 每类页面的 Frontmatter

**通用规则：**
- YAML frontmatter 里 `[[link]]` 值必须用双引号包起来
- 正文中文（允许混入英文术语），frontmatter 与硬事实用英文原文
- 每页必须 ≥ 2 条 `[[cross-ref]]`
- 每页显式声明 `extension_points` 与 `consumer_constraints_expected`（可为空列表）

### 6.1 `rules/` — MUST/SHOULD 规则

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

正文段落顺序（强制）：`## Rule` → `## Bad` → `## Good` → `## Why` → `## Detection`

### 6.2 `snippets/` — 可粘贴骨架

```yaml
---
type: snippet
id: SNIP-{DOMAIN}-{NNN}
title: "英文简述功能"
release_min: 7.40
style: modern | classic
depends_on: "[[api-page1]], [[api-page2]]"
enforces_rules: "[[R-XXX-001]], [[R-YYY-002]]"
inputs: [{name, type, source: "user | context"}]
outputs: [{name, type}]
extension_points:
  - key: logging_class
    kind: class
    default: null
    required_by_consumer: true
    description: "..."
consumer_constraints_expected: []
confidence: high | medium | low
---
```

正文：一段中文说明 + 完整可运行代码块（含空槽 `{{ext:xxx}}`）+ 可选 `## Variants`。

### 6.3 `api/` — 精确签名

```yaml
---
type: api
kind: function_module | bapi | class | method | badi | cds_view | table | structure
name: BAPI_MATERIAL_SAVEDATA
release_min: 4.6
importing:
  - {name, type, optional: bool, default: null}
exporting: []
changing: []
tables: []
returning: null
raises: []
transactional: true | false
requires_commit: "[[BAPI_TRANSACTION_COMMIT]]"
package: null
fields:
  - {name, type, key: bool, description: "中文简述"}
common_mistakes: ["中文一行一条"]
related_rules: "[[R-XXX-001]]"
related_snippets: "[[SNIP-XXX-001]]"
sources: "[[source-page]]"
extension_points: []
consumer_constraints_expected: []
confidence: high | medium | low
---
```

正文尽量短：一段中文"用途" + 可选"典型调用"引 `[[snippet]]`。不重复 frontmatter。

### 6.4 `language/` — ABAP 语言构造

```yaml
---
type: language
title: "SELECT ... FOR ALL ENTRIES"
aliases: [FOR ALL ENTRIES, FAE, 分批 IN]
category: open-sql | control-flow | oo | string-processing | ...
release_min: 4.6
release_modern_variant: null | "7.40+ inline"
related_rules: "[[R-SELECT-FAE-001]]"
related_pitfalls: "[[pitfall-page]]"
sources: "[[source-page]]"
extension_points: []
consumer_constraints_expected: []
confidence: high
---
```

正文：`## 语法` → `## 语义` → `## 何时用` → `## 陷阱概述`

### 6.5 `patterns/` — 高阶多步组合

```yaml
---
type: pattern
title: "英文名 + 中文别名"
problem: "一行中文问题描述"
applies_to: [tag]
release_min: 7.40
uses_api: "[[api-page1]], [[api-page2]]"
enforces_rules: "[[R-XXX-001]]"
alternatives: "[[other-pattern]]"
origin_task: null | "DEV-YYYY-MM-slug"
sources: "[[source-page]]"
extension_points: []
consumer_constraints_expected: []
confidence: high | medium | low
---
```

正文：`## Problem` → `## Solution`（含代码骨架） → `## Consequences` → `## Alternatives`

### 6.6 `pitfalls/` — 具名反模式

```yaml
---
type: pitfall
id: PIT-{DOMAIN}-{NNN}
title: "现象英文名 + 中文别名"
signals: ["dump 消息片段", "ST22 关键字", "症状关键词"]
severity: high | medium | low
root_cause_summary: "一行英文"
fix_via_rule: "[[R-XXX-001]]"
fix_via_snippet: "[[SNIP-XXX-001]]"
sources: "[[source-page]]"
origin_task: null | "DEV-YYYY-MM-slug"
extension_points: []
consumer_constraints_expected: []
confidence: high | medium | low
---
```

正文：`## 现象` → `## 根因` → `## 修法` → `## 如何预防`

### 6.7 `sources/` — 源摘要

```yaml
---
type: source
title: "源文档标题（原文语言）"
slug: summary-{slug}
source_file: raw/.../{filename}
source_hash: sha256:...
lang: en | zh | mixed
date_published: YYYY-MM-DD | null
date_ingested: YYYY-MM-DD
key_claims: ["中文一行一条"]
extracted_identifiers_count: 0
pages_derived: "[[rule1]], [[api1]], ..."
confidence: high | medium | low
---
```

### 6.8 `syntheses/` — 跨源综合

```yaml
---
type: synthesis
title: "英文标题 + 中文别名"
question: "一行原始问题"
sources: "[[source1]], [[source2]]"
filed_from: query | task
date: YYYY-MM-DD
supersedes: null | "[[older-synthesis]]"
extension_points: []
consumer_constraints_expected: []
---
```

---

## 7. Agent 工具目录

### A. Ingest 组

- **`extract_source(file_path)`** — 按扩展名分发：
  - `.pdf` → pypdf
  - `.pptx/.docx` → markitdown
  - `.html` → readability
  - `.abap/.clas/.fugr` → 直接读 + lexer 提取声明（表名/FM 调用/CDS 名）
  - `.log/.txt` → 直接读 + 正则提取 dump 关键字段
  - 输出：`/tmp/{slug}.md` + `/tmp/{slug}.identifiers.json`

- **`check_prior_ingest(source_hash | scope_hint)`** — 用文件 hash 优先

- **`read_wiki_state(mode)`** — mode: `ingest` / `lint` / `query` / `assemble`

- **`analyze_source(content, identifiers, wiki_state)`** — 决定要建/更新哪几类页面

- **`write_pages(analysis)`** — 硬校验：`api/` 页签名字段必须在 identifiers.json 找到

- **`update_index / update_overview / append_log`** — 与源项目同

### B. Query 组（人类自然语言问答）

- **`search_wiki(question)`** — 索引优先，允许语义扩展
- **`verify_identifiers(question)`** — ABAP 硬 ID 正则：
  - 表名 `[A-Z][A-Z0-9_]{2,15}`
  - FM 名 `[A-Z][A-Z0-9_/]+`
  - CDS view
  - 事务码 `[A-Z][A-Z0-9]{1,3}`
  - SAP Note `[0-9]{6,8}`
  - Rule ID `R-[A-Z]+-[0-9]{3}` / Snippet ID `SNIP-[A-Z]+-[0-9]{3}`
- **`synthesize_answer(pages, q, identifiers)`** — 中文答复，保留英文标识符原文，附 `[[wiki-link]]`

### C. Assemble 组（AI coding agent 消费）

- **`parse_coding_context(context)`** — 解析结构化输入（含 `tenant_ctx`）
- **`assemble_context(parsed)`** — 组装知识包，输出固定 schema JSON：
  ```
  {
    rules: [{id, severity, one_line}],
    api_signatures: [{name, kind, signature_frontmatter}],
    snippets: [{id, code_with_ext_slots_rendered, release_min}],
    pitfalls_to_avoid: [{id, one_line_signal}],
    extension_points_unfilled: [{page, key, reason}],  // 若消费端未提供
    conflicts: [],
    citations: [wiki_page_paths]
  }
  ```
  - **硬约束**：只挑 `release_min ≤ release_target` 的内容；`style: classic` 时不返回 modern-only snippet
  - **严禁二次综合**：只筛选与拼接
- **`emit_context_pack(assembled, format)`** — `json` / `markdown-blocks`

### D. Task 组

- **`open_task(slug, task_md)`** — 建 `tasks/DEV-YYYY-MM-<slug>/`
- **`attach_evidence(task, file, kind)`** — kind: `dump | code | trace | screenshot | note`
- **`close_task(task, outcome_md)`** — 强校验 `outcome.md` 必须有 `wiki_updates` 字段
- **`promote_from_task(task, target_wiki_path, type)`** — 反哺 wiki，走 write_pages 硬校验
- **`lint_scan()`** — 除源项目检查项，加：
  - 三方向引用检查（wiki 内允许，Z/Y 前缀标识符扫描）
  - `api/` release_min 缺失检查
  - `snippets/` 代码块语法可 parse 检查
  - 空槽契约完整性检查

---

## 8. Orchestration

### `ingest [source]`
```
extract_source(file, identifiers=auto)
→ check_prior_ingest(hash)
→ read_wiki_state("ingest")
→ analyze_source(content, identifiers, state)
→ write_pages(analysis) [硬校验]
→ update_index / update_overview / append_log
```
端到端，无停顿。

### `query [question]`（人用）
```
search_wiki → verify_identifiers → Read pages → synthesize_answer → (可选 file synthesis) → append_log
```

### `assemble [coding_context_json]`（AI coding agent 用）
```
parse_coding_context → read_wiki_state("assemble") → 索引筛选 rules/api/snippets/pitfalls
→ assemble_context [不综合、只筛拼、渲染空槽] → emit_context_pack(format)
```
返回 JSON，不写 log（频次太高）。

### `task open|attach|close|promote`
四个原子子命令。`promote` 内部调 `write_pages` 走硬校验。

### `lint`
```
read_wiki_state("lint") → lint_scan → (可选) write_pages 修复 → append_log
```

---

## 9. Tasks 目录约束

**目录结构：**
```
tasks/
├── task-flow.md
└── DEV-YYYY-MM-<slug>/
    ├── task.md
    ├── evidence/
    ├── notes.md
    └── outcome.md
```

**`task.md` frontmatter：**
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

**`outcome.md` frontmatter（close_task 强校验）：**
```yaml
---
task: DEV-YYYY-MM-<slug>
status: completed | abandoned
closed: YYYY-MM-DD
wiki_updates:
  - {action: create | update, target: "wiki/rules/R-...", kind: rule}
  - {action: none, reason: "本次未产生可复用知识"}
verified_identifiers: ["MARA", "BAPI_XXX"]
---
```

**硬约束：**
1. `evidence/` 不进 wiki 权威层，除非 `outcome.md` 明确 promote
2. `open`/`in-progress` 的 task 不能被 assemble/query 引用
3. `promote_from_task` 内部走 `write_pages` 所有硬校验
4. tasks 里禁止出现具体客户数据（前缀 `Z*` / `Y*` 若与真实客户系统有关必须脱敏）

---

## 10. 首版内容清单（一次性端到端交付）

**目录骨架：**所有目录 + 空的 `index.md` `log.md` `overview.md` `overview-details.md`（含 frontmatter 占位）

**核心文档：**
- `CLAUDE.md`（约 500–700 行）：identity / purpose / structure / safety / 双语约定 / 反幻觉规则 / wiki schema / tool catalog / orchestration
- `AGENT.md`：极简入口，指向 CLAUDE.md
- `purpose.md`：中英双语混合，说明宗旨
- `README.md`：中文，人类可读的项目介绍

**流程说明：**
- `tasks/task-flow.md`：说明 task 四态流转与 promote 规则

**辅助脚本：**
- `skill/list-raw-ingest-status.md`：沿用源项目，输出格式适配新 wiki

**首版示例内容**（走通一次全流程，验证 schema 可用）：
- ingest 至少一份 raw 素材（小段 SAP Help HTML 或内部 PPT），产出对应 `sources/` + ≥3 个下游页面
- 手工写 3 条 rules（如 `R-SELECT-FAE-001` `R-BAPI-COMMIT-001` `R-STRING-CONCAT-MODERN`）
- 手工写 2 个 snippets 引用上述 rules（至少一个含 `{{ext:xxx}}` 空槽）
- 手工写 2 个 api 页（一个 FM，一个 table）
- 手工写 1 个 pattern + 1 个 pitfall，形成交叉引用闭环
- 一个 `tasks/DEV-2026-07-example/` 目录，展示 open → close → promote 完整链路
- `overview.md` 反映上述内容

**明确不做的**：
- 不做 UI（wiki = markdown 文件树，靠 IDE/编辑器浏览）
- 不做 CI/CD 自动 ingest（第一版所有 orchestration 手动触发）
- 不做多用户/权限（单人仓库）
- 不做 Confluence 双向同步
- 不做代码生成本身（wiki 是喂给别的 AI 的）
- 不做客户数据存储 / tenant 目录 / 多客户隔离

---

## 11. 与源项目 content-incident-repo 的差异对照

| 维度 | content-incident-repo | 9wayWIKI |
|---|---|---|
| 定位 | 集成内容知识库 + incident triage | ABAP AI-coding 操作手册 |
| 主消费者 | 人 + Claude Code agent | AI coding agent（主）+ 人（辅） |
| 页面分类 | sources/concepts/entities/comparisons/syntheses | rules/snippets/api/language/patterns/pitfalls/sources/syntheses |
| Case 语义 | 被动接收的 support incident | 主动的开发任务 + 反哺 wiki |
| 语言 | 英文为主 | 中文为主（英文骨架 + 中文肉） |
| 反幻觉锚点 | SAP_COM_XXXX / scope item ID | 表名/FM/CDS/事务码/SAP Note + 客户前缀禁令 + 空槽契约 |
| 多客户/环境 | 单一知识源 | 通用层 + 客户可插入设计（Extension Points） |
| Orchestration | ingest / query / lint | ingest / query / **assemble** / task / lint |

---

## 12. 术语表

- **standard 层**：通用 ABAP 知识，本仓库当前唯一层。
- **tenant**：客户环境。本版**不存储 tenant 数据**，只提供空槽接口。
- **Extension Point / 空槽**：wiki 页面中形如 `{{ext:xxx}}` 的命名占位符，声明"此处依赖客户环境"。
- **Tenant Context / 客户上下文**：`assemble_context` 输入中的 `tenant_ctx` 对象，由消费端提供，用于渲染空槽和叠加约束。
- **硬事实**：不允许 LLM 推理、必须逐字来源的技术标识符。
- **软事实**：允许 LLM 基于源材料推理的经验判断、组合模式、预防建议。
- **promote**：将 task 中验证过的知识写入 wiki 权威层的动作，需通过 write_pages 硬校验。
