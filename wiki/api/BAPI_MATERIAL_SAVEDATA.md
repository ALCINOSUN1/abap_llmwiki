---
type: api
kind: bapi
name: BAPI_MATERIAL_SAVEDATA
release_min: 4.6
importing:
  - {name: HEADDATA, type: "BAPIMATHEAD", optional: false, default: null}
  - {name: CLIENTDATA, type: "BAPI_MARA", optional: true, default: null}
  - {name: CLIENTDATAX, type: "BAPI_MARAX", optional: true, default: null}
exporting:
  - {name: RETURN, type: "BAPIRET2", optional: false, default: null}
changing: []
tables:
  - {name: MATERIALDESCRIPTION, type: "BAPI_MAKT", optional: true, default: null}
returning: null
raises: []
transactional: true
requires_commit: "[[BAPI_TRANSACTION_COMMIT]]"
package: null
fields: []
common_mistakes:
  - "调用后未跟 BAPI_TRANSACTION_COMMIT —— 修改被丢弃"
  - "只填 CLIENTDATA 不填 CLIENTDATAX —— X 结构标志位缺失，字段不写入"
  - "忽略 RETURN 表中的 TYPE='E' 消息，误以为成功"
related_rules: "[[R-BAPI-COMMIT-001]]"
related_snippets: "[[SNIP-BAPI-COMMIT-001]]"
sources: "[[summary-select-for-all-entries-seed]]"
extension_points: []
consumer_constraints_expected: []
confidence: high
---

# BAPI_MATERIAL_SAVEDATA

创建或更新物料主数据。

## 用途

事务性 BAPI，写入 `MARA` / `MAKT` 等表。必须在同一 LUW 内调用 
`[[BAPI_TRANSACTION_COMMIT]]` 提交，否则修改回滚。

## 典型调用

参见 [[SNIP-BAPI-COMMIT-001]]。
