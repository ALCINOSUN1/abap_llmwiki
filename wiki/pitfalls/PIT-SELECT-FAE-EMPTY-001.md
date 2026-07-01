---
type: pitfall
id: PIT-SELECT-FAE-EMPTY-001
title: "SELECT FOR ALL ENTRIES on empty driver table reads full table（FAE 空表拉全表）"
signals:
  - "TIME_OUT dump on SELECT statement"
  - "DBIF_RSQL_TABLE_UNKNOWN or slow-query alert on MARA/VBAK/other large master tables"
  - "生产 batch job 从秒级突然变分钟级"
severity: high
root_cause_summary: "SELECT ... FOR ALL ENTRIES IN itab drops the WHERE condition when itab is empty, causing full-table read"
fix_via_rule: "[[R-SELECT-FAE-001]]"
fix_via_snippet: null
sources: "[[summary-select-for-all-entries-seed]]"
origin_task: null
extension_points: []
consumer_constraints_expected: []
confidence: high
---

## 现象

- ST22 dump `TIME_OUT` 指向一个 `SELECT ... FOR ALL ENTRIES` 语句
- SM50 显示 work process 长时间挂在 SELECT 上
- DB trace（ST05）显示查询没有 WHERE 条件，返回百万行

## 根因

ABAP 运行时对 `FOR ALL ENTRIES IN itab` 的处理：**若 `itab` 为空，整个 WHERE 子句被丢弃**。 
这不是 bug，是文档化的行为，但在实践中经常导致灾难。

## 修法

在 SELECT 前加空表守卫：

```abap
IF lt_driver IS NOT INITIAL.
  SELECT ...
    FOR ALL ENTRIES IN @lt_driver
    WHERE ...
ENDIF.
```

参见 [[R-SELECT-FAE-001]]。

## 如何预防

- **代码审查阶段：** 所有 `FOR ALL ENTRIES` 必须目视确认有守卫（可用 detection grep）
- **静态检查：** ATC / Code Inspector 有对应 check
- **运行时兜底：** 若无法完全消除，至少在关键 batch job 入口打日志 `IF lt_driver IS INITIAL`
- **数据模型层面：** 若驱动表来自另一 DB 表，改用 JOIN 或 CDS association，从根源上消除这个模式
