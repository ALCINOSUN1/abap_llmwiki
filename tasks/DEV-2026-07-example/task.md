---
type: task
id: DEV-2026-07-example
title: "为大规模物料读取加入分批 FAE 支持"
status: completed
opened: 2026-07-01
closed: 2026-07-01
kind: performance
release_target: 7.52
related_wiki: "[[R-SELECT-FAE-001]], [[MARA]], [[read-material-with-audit]]"
---

# 为大规模物料读取加入分批 FAE 支持

## 背景

现有 [[read-material-with-audit]] pattern 已经防了空表全读的坑，但**没有考虑驱动表
非常大的场景**。当 `it_matnr` 超过一定行数（观测到 5000+ 时明显退化）后，`FOR ALL 
ENTRIES` 在 DB 侧展开的 IN 列表变得过大，可能触发：
- DB 层执行计划回退到 full scan
- 网络往返分批过多，累计延迟不可接受
- 内存峰值过高

## 目标

- 决定"何时该分批"的阈值（默认 1000，可覆盖）
- 给出可复用的分批读取 snippet
- 归纳一条新 rule：驱动表可能超过 N 行时必须分批

## 验证标准

- 产出一个可 promote 到 wiki 的 rule 草稿
- （若适用）产出一个新 snippet 草稿
- outcome.md 明确列出 wiki_updates
- promote 后跑 validate 全绿

## 相关

- [[R-SELECT-FAE-001]] —— 空表守卫（本 task 的兄弟规则）
- [[MARA]] —— 触发场景之一
- [[read-material-with-audit]] —— 需增强的 pattern
