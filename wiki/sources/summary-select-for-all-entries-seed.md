---
type: source
title: "SELECT FOR ALL ENTRIES seed excerpt"
slug: summary-select-for-all-entries-seed
source_file: raw/sap_docs/select-for-all-entries-seed.md
source_hash: sha256:c9f0ed259c88c28fecdbea59cebf4da1efdd0b28f6b06c3fb3ddfc2cb0cf10b0
lang: mixed
date_published: null
date_ingested: "2026-07-01"
key_claims:
  - "SELECT ... FOR ALL ENTRIES 在源表为空时会读取全表"
  - "结果集自动去重"
  - "自 4.6C 起可用；7.40 明确了去重行为"
  - "BAPI 修改数据必须紧跟 BAPI_TRANSACTION_COMMIT"
  - "7.40+ 起字符串模板 `|{ }|` 优于 CONCATENATE"
extracted_identifiers_count: 6
pages_derived: "[[R-SELECT-FAE-001]], [[R-SELECT-FAE-BATCH-001]], [[R-BAPI-COMMIT-001]], [[R-STRING-CONCAT-MODERN-001]], [[MARA]], [[BAPI_MATERIAL_SAVEDATA]], [[select-for-all-entries]], [[PIT-SELECT-FAE-EMPTY-001]]"
confidence: high
---

# SELECT FOR ALL ENTRIES — Source Summary

## Overview

本页是 `raw/sap_docs/select-for-all-entries-seed.md` 的结构化摘要。原文是 SAP Help 
关于 `SELECT ... FOR ALL ENTRIES` 的公开文档摘录 + 通用内部编码规范混合，脱敏后作为
9wayWIKI 首版 seed 素材。

## Extracted Identifiers

- Table: `MARA`（字段 `MATNR` / `MTART` / `MEINS`）
- Keywords: `SELECT`, `FOR ALL ENTRIES`, `IS NOT INITIAL`
- FMs: `BAPI_TRANSACTION_COMMIT`, `BAPI_TRANSACTION_ROLLBACK`, `BAPI_MATERIAL_SAVEDATA`
- Releases: 4.6C, 7.40
- String template syntax: `|{ }|`

## Key Claims（中文一行一条）

参见 frontmatter `key_claims`。

## Derived Pages

参见 frontmatter `pages_derived`。所有下游页面均由本源材料直接支撑。
