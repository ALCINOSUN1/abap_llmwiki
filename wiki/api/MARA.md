---
type: api
kind: table
name: MARA
release_min: 4.6
transactional: false
package: null
fields:
  - {name: MATNR, type: "CHAR 40", key: true, description: "物料号"}
  - {name: MTART, type: "CHAR 4", key: false, description: "物料类型"}
  - {name: MEINS, type: "UNIT 3", key: false, description: "基本计量单位"}
common_mistakes:
  - "把 MATNR 当作纯数字处理 —— 它是 CHAR，前导零有意义"
  - "读取时不加 CLIENT，跨集团错取数据（SELECT 默认加 MANDT）"
related_rules: "[[R-SELECT-FAE-001]]"
related_snippets: "[[SNIP-STRING-TEMPLATE-001]]"
sources: "[[summary-select-for-all-entries-seed]]"
extension_points: []
consumer_constraints_expected: []
confidence: high
---

# MARA — Material Master (General Data)

物料主数据主表，一物料一行。

## 用途

物料级不区分工厂/存储位置的通用属性。工厂级见 `MARC`，仓储级见 `MARD`。

## 典型调用

参见 [[SNIP-STRING-TEMPLATE-001]]。
