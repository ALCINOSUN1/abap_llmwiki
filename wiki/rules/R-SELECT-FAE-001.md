---
type: rule
id: R-SELECT-FAE-001
severity: MUST
title: "Check driver table IS NOT INITIAL before SELECT ... FOR ALL ENTRIES"
applies_to: [open-sql, performance]
release_min: 4.6
release_max: null
style: any
sources: "[[summary-select-for-all-entries-seed]]"
related_api: "[[MARA]]"
related_pitfall: "[[PIT-SELECT-FAE-EMPTY-001]]"
detection: "grep -nE 'FOR ALL ENTRIES IN' *.abap  # then verify each has IS NOT INITIAL guard within 5 lines above"
extension_points: []
consumer_constraints_expected: []
confidence: high
---

## Rule

Every `SELECT ... FOR ALL ENTRIES IN itab` MUST be guarded by 
`IF itab IS NOT INITIAL ... ENDIF`.

## Bad

```abap
SELECT matnr, mtart
  FROM mara
  INTO TABLE @DATA(lt_mat)
  FOR ALL ENTRIES IN @lt_matnr
  WHERE matnr = @lt_matnr-matnr.
```

## Good

```abap
IF lt_matnr IS NOT INITIAL.
  SELECT matnr, mtart
    FROM mara
    INTO TABLE @DATA(lt_mat)
    FOR ALL ENTRIES IN @lt_matnr
    WHERE matnr = @lt_matnr-matnr.
ENDIF.
```

## Why

当 `lt_matnr` 为空时，`FOR ALL ENTRIES` 的 WHERE 条件被完全丢弃，SELECT 变成"读全表"。 
对于 `MARA` 这种大表，一次误触发可能拉回百万行、拖垮数据库。参见 
[[PIT-SELECT-FAE-EMPTY-001]]。

## Detection

`grep -nE 'FOR ALL ENTRIES IN' *.abap`，然后对每处向上看 5 行内是否有 
`IS NOT INITIAL` 守卫。
