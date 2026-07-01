# 9wayWIKI Index

按类别列出所有 wiki 页面。

## Rules（规则）

- [[R-SELECT-FAE-001]] — MUST — Check driver table IS NOT INITIAL before SELECT ... FOR ALL ENTRIES
- [[R-SELECT-FAE-BATCH-001]] — SHOULD — Batch SELECT FOR ALL ENTRIES when driver table may exceed 1000 rows
- [[R-BAPI-COMMIT-001]] — MUST — Call BAPI_TRANSACTION_COMMIT after every data-changing BAPI
- [[R-STRING-CONCAT-MODERN-001]] — SHOULD — Prefer string templates over CONCATENATE on 7.40+

## Snippets（骨架代码）

- [[SNIP-BAPI-COMMIT-001]] — Call BAPI_MATERIAL_SAVEDATA with commit and audit logging（含 `logging_class` 空槽）
- [[SNIP-STRING-TEMPLATE-001]] — Build material description message using string template

## API（精确签名）

- [[MARA]] — Table — Material Master (General Data)
- [[BAPI_MATERIAL_SAVEDATA]] — BAPI — Create/update material master

## Language（ABAP 语言构造）

- [[select-for-all-entries]] — SELECT ... FOR ALL ENTRIES

## Patterns（高阶模式）

- [[read-material-with-audit]] — Read material master with audit logging（含 `logging_class` 空槽）

## Pitfalls（反模式）

- [[PIT-SELECT-FAE-EMPTY-001]] — SELECT FOR ALL ENTRIES on empty driver table reads full table

## Sources（源摘要）

- [[summary-select-for-all-entries-seed]] — Combined SAP Help + internal coding standards（seed）

## Syntheses（跨源综合）

_首版无 syntheses。将由 query 或 task promote 落地。_
