---
type: snippet
id: SNIP-BAPI-COMMIT-001
title: "Call BAPI_MATERIAL_SAVEDATA with commit and audit logging"
release_min: 7.40
style: modern
depends_on: "[[BAPI_MATERIAL_SAVEDATA]], [[MARA]]"
enforces_rules: "[[R-BAPI-COMMIT-001]]"
inputs:
  - {name: is_head, type: "BAPIMATHEAD", source: "user"}
  - {name: is_client, type: "BAPI_MARA", source: "user"}
  - {name: is_clientx, type: "BAPI_MARAX", source: "user"}
outputs:
  - {name: rs_return, type: "BAPIRET2"}
extension_points:
  - key: logging_class
    kind: class
    default: null
    required_by_consumer: true
    description: "客户日志类，必须实现 static method write_audit( iv_action iv_object iv_result )"
consumer_constraints_expected: []
confidence: high
---

# Call BAPI_MATERIAL_SAVEDATA with commit and audit logging

## 说明

标准 BAPI 调用骨架：调 BAPI → 检查 RETURN → 成功走 COMMIT + 审计日志，失败走 ROLLBACK。 
审计日志类由消费端注入（空槽 `logging_class`）。

## Code

```abap
DATA: ls_return TYPE bapiret2.

CALL FUNCTION 'BAPI_MATERIAL_SAVEDATA'
  EXPORTING headdata    = is_head
            clientdata  = is_client
            clientdatax = is_clientx
  IMPORTING return      = ls_return.

IF ls_return-type CA 'AE'.
  CALL FUNCTION 'BAPI_TRANSACTION_ROLLBACK'.
  {{ext:logging_class}}=>write_audit(
    iv_action = 'MATERIAL_SAVE'
    iv_object = is_head-material
    iv_result = 'FAIL' ).
ELSE.
  CALL FUNCTION 'BAPI_TRANSACTION_COMMIT'
    EXPORTING wait = 'X'.
  {{ext:logging_class}}=>write_audit(
    iv_action = 'MATERIAL_SAVE'
    iv_object = is_head-material
    iv_result = 'OK' ).
ENDIF.

rs_return = ls_return.
```

## Variants

- 若消费端无审计需求，`tenant_ctx.extensions.logging_class` 可传入一个 no-op 类 
  (e.g. `CL_ABAP_NULL_LOGGER`)。
- 若 release < 7.40，CALL FUNCTION 的 inline `@DATA` 需要展开为显式 `DATA` 声明。
