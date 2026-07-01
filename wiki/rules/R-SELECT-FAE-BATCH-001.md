---
type: rule
id: R-SELECT-FAE-BATCH-001
severity: SHOULD
title: "Batch SELECT FOR ALL ENTRIES when driver table may exceed 1000 rows"
applies_to: [open-sql, performance]
release_min: 4.6
release_max: null
style: any
sources: "[[summary-select-for-all-entries-seed]]"
related_api: "[[MARA]]"
related_pitfall: "[[PIT-SELECT-FAE-EMPTY-001]]"
detection: "grep -nE 'FOR ALL ENTRIES IN' *.abap  # 检查每处驱动表最大可能规模"
extension_points: []
consumer_constraints_expected:
  - "阈值默认 1000 行，客户可通过 tenant_ctx.constraints 覆盖"
confidence: medium
origin_task: DEV-2026-07-example
---

## Rule

若 `SELECT ... FOR ALL ENTRIES IN itab` 的驱动表 `itab` 在生产场景下可能超过 
**1000 行**，SHOULD 采用分批循环调用；每批 500–1000 行为宜。

## Bad

```abap
" it_matnr 可能高达 10000+ 行 —— 单次 FAE 会退化
IF it_matnr IS NOT INITIAL.
  SELECT matnr, mtart
    FROM mara
    INTO TABLE @DATA(lt_mat)
    FOR ALL ENTRIES IN @it_matnr
    WHERE matnr = @it_matnr-table_line.
ENDIF.
```

## Good

```abap
CONSTANTS c_batch_size TYPE i VALUE 1000.
DATA lt_batch LIKE it_matnr.
DATA lt_mat_all TYPE STANDARD TABLE OF mara.

IF it_matnr IS NOT INITIAL.
  DATA(lv_total) = lines( it_matnr ).
  DATA(lv_from)  = 1.
  WHILE lv_from <= lv_total.
    DATA(lv_to) = nmin( val1 = lv_from + c_batch_size - 1 val2 = lv_total ).
    lt_batch = VALUE #( FOR i = lv_from THEN i + 1 WHILE i <= lv_to ( it_matnr[ i ] ) ).
    SELECT matnr, mtart
      FROM mara
      APPENDING TABLE @lt_mat_all
      FOR ALL ENTRIES IN @lt_batch
      WHERE matnr = @lt_batch-table_line.
    lv_from = lv_to + 1.
  ENDWHILE.
ENDIF.
```

## Why

单次 FAE 展开的 IN 列表在 DB 侧被 profile parameter `rsdb/max_blocking_factor` 
再切分，每批一次 round-trip。驱动表 10000 行时会产生 1000–2000 次 round-trip， 
延迟累积到秒级。手动分批把批量放到 ABAP 侧控制，可稳定在 500–1000 行 / 批，减少
过分切分带来的开销。

阈值 1000 是**中位可推广值**（confidence: medium），客户系统实际拐点受 DB 类型、
网络延迟、`rsdb/max_blocking_factor` 影响。生产采用前建议实测。

## Detection

见 frontmatter `detection`。人工判断"驱动表最大可能规模"是关键 —— 静态检查无法给出。
