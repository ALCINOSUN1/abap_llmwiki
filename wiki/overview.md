# 9wayWIKI Overview

紧凑综述 —— 每次 ingest 都会读这个文件。保持简短。

## 覆盖统计（截至 2026-07-01）

- Rules: 4（R-SELECT-FAE-001, R-BAPI-COMMIT-001, R-STRING-CONCAT-MODERN-001, R-SELECT-FAE-BATCH-001）
- Snippets: 2（SNIP-BAPI-COMMIT-001, SNIP-STRING-TEMPLATE-001）
- API pages: 2（MARA, BAPI_MATERIAL_SAVEDATA）
- Language: 1（select-for-all-entries）
- Patterns: 1（read-material-with-audit）
- Pitfalls: 1（PIT-SELECT-FAE-EMPTY-001）
- Sources ingested: 1（summary-select-for-all-entries-seed）
- Syntheses: 0
- Completed tasks: 1（DEV-2026-07-example）

## 覆盖域

- **Open SQL:** SELECT FOR ALL ENTRIES 的空表守卫 + 分批阈值
- **BAPI/Transaction:** COMMIT/ROLLBACK 契约
- **String processing:** 7.40+ 字符串模板现代化
- **Master data:** MARA 表基础字段
- **Master data BAPI:** BAPI_MATERIAL_SAVEDATA

## 关键 Extension Points（跨多页复用的空槽）

- `logging_class` — 客户审计日志类
  - 使用于：`SNIP-BAPI-COMMIT-001`, `read-material-with-audit`
  - 契约：static method `write_audit( iv_action iv_object iv_result )`

## 已知空缺

见 `overview-details.md` 的"已知空缺"章节。
