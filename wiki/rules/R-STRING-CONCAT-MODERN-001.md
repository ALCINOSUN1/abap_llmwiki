---
type: rule
id: R-STRING-CONCAT-MODERN-001
severity: SHOULD
title: "Prefer string templates over CONCATENATE on 7.40+"
applies_to: [string-processing, modernization]
release_min: 7.40
release_max: null
style: modern
sources: "[[summary-select-for-all-entries-seed]]"
related_api: null
related_pitfall: null
detection: 'grep -nE ''^\s*CONCATENATE\s'' *.abap  # 每处判断能否改写为 |...{ }...|'
extension_points: []
consumer_constraints_expected:
  - "若 release_target < 7.40，本 rule 不适用，退回 classic CONCATENATE"
confidence: high
---

## Rule

在 release ≥ 7.40 的系统中，SHOULD 使用字符串模板 `|...{ }...|` 替代 
`CONCATENATE ... INTO ... SEPARATED BY`。

## Bad

```abap
CONCATENATE 'Material' lv_matnr 'not found' INTO lv_msg SEPARATED BY space.
```

## Good

```abap
DATA(lv_msg) = |Material { lv_matnr } not found|.
```

## Why

字符串模板：
- 表达式内联，可读性高
- 单一语句，减少中间变量
- 支持格式化选项 `|{ lv_num NUMBER = USER }|`

CONCATENATE 在 7.40+ 仍然合法（不是 MUST_NOT），但新代码应偏好现代写法。

## Detection

见 frontmatter `detection`。若 `tenant_ctx.release_target < 7.40`，assemble_context 
会自动过滤掉本 rule。
