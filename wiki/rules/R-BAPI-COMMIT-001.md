---
type: rule
id: R-BAPI-COMMIT-001
severity: MUST
title: "Call BAPI_TRANSACTION_COMMIT after every data-changing BAPI"
applies_to: [bapi, transaction]
release_min: 4.6
release_max: null
style: any
sources: "[[summary-select-for-all-entries-seed]]"
related_api: "[[BAPI_MATERIAL_SAVEDATA]]"
related_pitfall: null
detection: 'grep -nE ''^\s*CALL FUNCTION\s+.BAPI_'' *.abap  # 检查每处后续是否有 BAPI_TRANSACTION_COMMIT'
extension_points: []
consumer_constraints_expected: []
confidence: high
---

## Rule

任何修改数据的 BAPI（如 `BAPI_MATERIAL_SAVEDATA`）调用后，MUST 在同一 LUW 内调用 
`BAPI_TRANSACTION_COMMIT`（或在失败分支调用 `BAPI_TRANSACTION_ROLLBACK`）。

## Bad

```abap
CALL FUNCTION 'BAPI_MATERIAL_SAVEDATA'
  EXPORTING headdata   = ls_head
            clientdata = ls_client
            clientdatax = ls_clientx
  IMPORTING return     = ls_return.
" 缺 COMMIT —— 修改在 LUW 结束时被丢弃
```

## Good

```abap
CALL FUNCTION 'BAPI_MATERIAL_SAVEDATA'
  EXPORTING headdata   = ls_head
            clientdata = ls_client
            clientdatax = ls_clientx
  IMPORTING return     = ls_return.

IF ls_return-type CA 'AE'.
  CALL FUNCTION 'BAPI_TRANSACTION_ROLLBACK'.
ELSE.
  CALL FUNCTION 'BAPI_TRANSACTION_COMMIT'
    EXPORTING wait = 'X'.
ENDIF.
```

## Why

BAPI 修改数据后驻留在更新任务缓冲区，只有 `COMMIT WORK`（BAPI_TRANSACTION_COMMIT 内部
触发）才会真正落库。没有 commit，LUW 结束时缓冲区被回滚，调用者以为成功但数据未写入。

## Detection

见 frontmatter `detection`。
