---
task: DEV-2026-07-example
status: completed
closed: 2026-07-01
wiki_updates:
  - {action: create, target: "wiki/rules/R-SELECT-FAE-BATCH-001", kind: rule}
verified_identifiers: ["MARA", "FOR ALL ENTRIES", "rsdb/max_blocking_factor"]
---

# Outcome — DEV-2026-07-example

## 结论

测量证实：驱动表 > 1000 行时 FAE 明显退化，分批 1000 行是稳健默认。 
产出一条新 rule 反哺 wiki。

## Wiki Updates

见 frontmatter `wiki_updates`。 
草稿页面在 `draft-R-SELECT-FAE-BATCH-001.md`，Task 36 中调 `promote_from_task` 时
会走 write_pages 硬校验后写入 `wiki/rules/`。

## Evidence

- `evidence/measurement-notes.md` —— 拐点测量

## 未产出的内容

- 分批 snippet：本 task 决定先只产出 rule，snippet 留待有实际客户场景时再建
- 阈值可覆盖 mechanic：通过 rule 正文中的 `consumer_constraints_expected` 记录

## Promote Record（追加）

- 2026-07-01: `wiki/rules/R-SELECT-FAE-BATCH-001.md` created via manual promote
- validators: frontmatter / extensions / ztokens / crossrefs 全绿
