---
type: snippet
id: SNIP-STRING-TEMPLATE-001
title: "Build material description message using string template"
release_min: 7.40
style: modern
depends_on: "[[MARA]]"
enforces_rules: "[[R-STRING-CONCAT-MODERN-001]]"
inputs:
  - {name: iv_matnr, type: "MATNR", source: "context"}
  - {name: iv_reason, type: "STRING", source: "user"}
outputs:
  - {name: rv_msg, type: "STRING"}
extension_points: []
consumer_constraints_expected: []
confidence: high
---

# Build material description message

## 说明

用 7.40 字符串模板构造多变量消息串。演示：内联表达式 + 数字格式化。

## Code

```abap
DATA: lv_count TYPE i VALUE 42.

rv_msg = |Material { iv_matnr } not found. Attempted { lv_count NUMBER = USER } lookups. Reason: { iv_reason }|.
```

## Variants

若 release < 7.40，退回 CONCATENATE：

```abap
DATA lv_count_c TYPE string.
lv_count_c = lv_count.
CONCATENATE 'Material' iv_matnr 'not found. Attempted' lv_count_c 'lookups. Reason:' iv_reason
  INTO rv_msg SEPARATED BY space.
```
