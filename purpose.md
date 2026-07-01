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
