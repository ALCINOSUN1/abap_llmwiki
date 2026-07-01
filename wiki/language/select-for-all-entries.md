---
type: language
title: "SELECT ... FOR ALL ENTRIES"
aliases: [FOR ALL ENTRIES, FAE, 分批 IN]
category: open-sql
release_min: 4.6
release_modern_variant: "7.40+ inline @DATA target"
related_rules: "[[R-SELECT-FAE-001]]"
related_pitfalls: "[[PIT-SELECT-FAE-EMPTY-001]]"
sources: "[[summary-select-for-all-entries-seed]]"
extension_points: []
consumer_constraints_expected: []
confidence: high
---

# SELECT ... FOR ALL ENTRIES

## 语法

```abap
SELECT col1, col2, ...
  FROM dbtab
  INTO TABLE @DATA(lt_target)
  FOR ALL ENTRIES IN @lt_driver
  WHERE key = @lt_driver-key.
```

## 语义

用 `lt_driver` 内表的内容展开成一系列 WHERE 子条件。DB 层可能拆多批查询后合并结果并
自动去重。

## 何时用

- 驱动表来自代码（不是另一张 DB 表）—— 无法用 JOIN
- 驱动表行数适中（几十到几千）—— 太大时考虑分批
- 结果集去重可接受 —— 若需保留重复，改用循环 SELECT SINGLE 或临时表 JOIN

## 陷阱概述

- **空表读全表** —— 参见 [[R-SELECT-FAE-001]] / [[PIT-SELECT-FAE-EMPTY-001]]
- **顺序不定** —— 结果集不保证顺序，必须 `SORT` 后处理
- **CDS view 上性能可能反不如 JOIN** —— CDS 内部会展开，评估执行计划
