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
