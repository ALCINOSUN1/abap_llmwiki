---
type: pattern
title: "Read material master with audit logging（读取物料主数据并审计）"
problem: "从物料号列表读取 MARA 数据，同时审计每次访问，防止空列表拉全表"
applies_to: [open-sql, audit]
release_min: 7.40
uses_api: "[[MARA]]"
enforces_rules: "[[R-SELECT-FAE-001]]"
alternatives: null
origin_task: null
sources: "[[summary-select-for-all-entries-seed]]"
extension_points:
  - key: logging_class
    kind: class
    default: null
    required_by_consumer: true
    description: "审计日志类，同 [[SNIP-BAPI-COMMIT-001]]"
consumer_constraints_expected: []
confidence: high
---

# Read material master with audit logging

## Problem

批量读取物料主数据（`MARA`）时，需要满足两个条件：
1. 防止空列表拉全表（[[R-SELECT-FAE-001]]）
2. 每次访问写审计日志（合规要求）

## Solution

```abap
METHOD read_materials.
  IF it_matnr IS INITIAL.
    {{ext:logging_class}}=>write_audit(
      iv_action = 'MARA_READ'
      iv_object = 'EMPTY_INPUT'
      iv_result = 'SKIP' ).
    RETURN.
  ENDIF.

  SELECT matnr, mtart, meins
    FROM mara
    INTO TABLE @rt_mat
    FOR ALL ENTRIES IN @it_matnr
    WHERE matnr = @it_matnr-table_line.

  {{ext:logging_class}}=>write_audit(
    iv_action = 'MARA_READ'
    iv_object = |{ lines( it_matnr ) } inputs, { lines( rt_mat ) } rows|
    iv_result = 'OK' ).
ENDMETHOD.
```

## Consequences

- **好处：** 单点保护空表 + 审计路径统一
- **代价：** 每次读多一次静态方法调用（可忽略）
- **前提：** 消费端必须注入 `logging_class`

## Alternatives

- 若客户系统用 AOP 拦截 DB 访问统一审计，本 pattern 可退化为纯守卫（去掉 `write_audit` 调用）
- 若批量非常大，考虑分批 + 游标而非一次 FAE
