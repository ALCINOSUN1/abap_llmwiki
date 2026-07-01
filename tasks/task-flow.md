# Task Flow / 任务生命周期

**Task = 一次开发活动**（新功能 / bugfix / 性能优化 / 调查 / 重构）。 
任务在 `tasks/DEV-YYYY-MM-<slug>/` 下管理，独立于 wiki 权威层。

## 四态状态机

```
        open ──────► in-progress ──────► completed ──► [可选] promote
          │                │                  │
          └── abandoned ◄──┴──────────────────┘
```

| 状态 | 语义 | 可写 wiki？ | 可被 assemble/query 引用？ |
|---|---|---|---|
| `open` | 任务已开单，未开始 | ❌ | ❌ |
| `in-progress` | 有 evidence 累积中 | ❌ | ❌ |
| `completed` | 有 `outcome.md`，可能待 promote | ❌（写在 task 目录内） | ⚠️ 仅当有 promote 后引用其产物 |
| `abandoned` | 放弃，`outcome.md` 说明原因 | ❌ | ❌ |

**硬规则：** `open` / `in-progress` 的 task 内容不能进 wiki 权威层。

## 目录约束

```
tasks/DEV-YYYY-MM-<slug>/
├── task.md          # 任务定义（必需）
├── notes.md         # 调查/决策过程（追加式）
├── evidence/        # dump/trace/screenshot/code（仅 task 内可见）
└── outcome.md       # 关闭时必需，含 wiki_updates 字段
```

## `task.md` frontmatter 契约

```yaml
---
type: task
id: DEV-YYYY-MM-<slug>
title: "中文任务标题"
status: open | in-progress | completed | abandoned
opened: YYYY-MM-DD
closed: null | YYYY-MM-DD
kind: feature | bugfix | performance | investigation | refactor
release_target: 7.52
related_wiki: "[[api-page]], [[pattern-page]]"
---
```

## `outcome.md` frontmatter 契约

关闭 task 时强制字段：

```yaml
---
task: DEV-YYYY-MM-<slug>
status: completed | abandoned
closed: YYYY-MM-DD
wiki_updates:
  - {action: create, target: "wiki/rules/R-XXX-001", kind: rule}
  - {action: update, target: "wiki/api/MARA", kind: api}
  # OR：
  - {action: none, reason: "本次未产生可复用知识"}
verified_identifiers: ["MARA", "BAPI_MATERIAL_SAVEDATA"]
---
```

`close_task` 校验：
- `wiki_updates` 非空（至少一条 `action: none` 的兜底记录）
- 若含 `create` / `update`，promote 必须走 `write_pages` 硬校验

## Promote 流程

```
task completed
  → 决定哪些 evidence/notes 值得反哺 wiki
  → 起草目标页面草稿（在 task 目录内）
  → 调 promote_from_task(task, target_wiki_path, type)
  → write_pages 硬校验（api 签名字段、release_min、extension_points、Z/Y 前缀…）
  → 通过 → 页面写入 wiki/
  → outcome.md 追加实际 promote 记录
  → append_log
```

**Promote 不通过的常见原因：**
- api 签名字段缺 `identifiers.json` 支撑
- snippet 缺 `release_min`
- snippet 用了 `{{ext:xxx}}` 但没在 `extension_points` 声明
- 出现具名 `Z*` / `Y*` 无"示例"标注

## 客户数据隔离

**Task 里禁止出现真实客户数据。** 若 evidence 涉及客户系统：
- 前缀 `Z*` / `Y*` 一律脱敏（如 `ZFI_INV_HDR` → `Z<CUST>_INV_HDR` 或改用 extension point）
- 客户报文 / 日志 / dump 抹除公司名、系统 ID、用户名
- 若无法脱敏，evidence 只保留在本地，`.gitignore` 已挡住 `*.tenant.local.*`

## 示例

见 `tasks/DEV-2026-07-example/`（首版含一个走通 open→close→promote 的完整链路示例）。
