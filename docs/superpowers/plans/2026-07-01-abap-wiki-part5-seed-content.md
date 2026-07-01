# 9wayWIKI ABAP AI Coding Wiki 实施计划 — Part 5（首版 seed 内容）

> **接续：** Part 4 完成后进入本部分。任务编号 21–32。

**本 Part 目标：** 手工写入首版 seed 内容 —— 一份 raw 素材、一份 source 摘要、3 rules、2 snippets、2 api pages、1 language、1 pattern、1 pitfall，形成一个完整的交叉引用闭环。每写一批就跑 validator，确保 schema 与内容双向对齐。

**seed 主题聚焦：** 三个高频 ABAP 主题：
1. `SELECT ... FOR ALL ENTRIES`（性能陷阱 + 空表检查）
2. `BAPI + COMMIT WORK`（事务边界）
3. 字符串拼接现代化（7.40+ 内联模板 vs `CONCATENATE`）

---

### Task 21: 写入 raw seed 素材

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/raw/sap_docs/select-for-all-entries-seed.md`

- [ ] **Step 1: 写 raw seed（脱敏版 SAP Help 摘录 + 内部规范混合）**

Write to `raw/sap_docs/select-for-all-entries-seed.md`:

```markdown
# SELECT ... FOR ALL ENTRIES — Seed Excerpt

**Source:** Combined excerpt from public SAP Help (help.sap.com/abapdocu) + generic internal coding standards. Sanitized, no customer identifiers.

**Ingested for:** 9wayWIKI first-release seed content.

---

## SAP Help — SELECT FOR ALL ENTRIES

The addition `FOR ALL ENTRIES IN itab` replaces the WHERE condition part 
`(col1, col2, ...) = (itab-col1, itab-col2, ...)` with the content of the internal 
table `itab`.

**Important:** If the internal table `itab` is initial (empty), the WHERE condition is 
ignored and **all rows** of the database table are read. To avoid this, always check 
`IF itab IS NOT INITIAL` before the SELECT.

**Duplicate rows:** Duplicate rows in the result set are automatically removed. If the 
target table does not contain all key fields of the internal table, the result may be 
smaller than expected.

**Release note:** Available since Release 4.6C. Behavior of duplicate-row removal 
clarified in 7.40.

---

## Internal coding standard (generic)

- **MUST** check `IS NOT INITIAL` before every `SELECT ... FOR ALL ENTRIES`.
- **SHOULD** consider CDS view with association or JOIN when the driver table is stable.
- **MUST NOT** rely on ordering of the result — always sort explicitly.

---

## Example — Bad

```abap
" No emptiness check — reads full MARA if lt_matnr is empty
SELECT matnr, mtart, meins
  FROM mara
  INTO TABLE @DATA(lt_mat)
  FOR ALL ENTRIES IN @lt_matnr
  WHERE matnr = @lt_matnr-matnr.
```

## Example — Good

```abap
IF lt_matnr IS NOT INITIAL.
  SELECT matnr, mtart, meins
    FROM mara
    INTO TABLE @DATA(lt_mat)
    FOR ALL ENTRIES IN @lt_matnr
    WHERE matnr = @lt_matnr-matnr.
ENDIF.
```

---

## Identifiers referenced

- Table: `MARA` (Material Master)
- Fields: `MATNR` (CHAR 40, key), `MTART` (CHAR 4), `MEINS` (UNIT 3)
- Keyword: `FOR ALL ENTRIES`
- Release: 4.6C, 7.40

---

## BAPI transaction boundary — generic

Every BAPI that changes data must be followed by `BAPI_TRANSACTION_COMMIT` (or 
`BAPI_TRANSACTION_ROLLBACK`) in the same LUW. Without commit, changes are held in 
the update task buffer and rolled back at LUW end.

- FM: `BAPI_TRANSACTION_COMMIT`
- FM: `BAPI_TRANSACTION_ROLLBACK`
- FM (example): `BAPI_MATERIAL_SAVEDATA` — creates/updates material master; requires commit.

---

## String concatenation — modernization note

Before 7.40, string concatenation used `CONCATENATE ... INTO ... SEPARATED BY`. 
Since 7.40, string templates `|{ }|` and inline expressions are preferred:

```abap
" Classic (still valid, verbose)
CONCATENATE 'Material' lv_matnr 'not found' INTO lv_msg SEPARATED BY space.

" Modern (7.40+, preferred)
DATA(lv_msg) = |Material { lv_matnr } not found|.
```

- Release for string templates: 7.40
- Keyword: string template `| ... |`, embedded expression `{ }`
```

- [ ] **Step 2: 校验 raw 文件存在**

Run:
```bash
ls -la "C:/Users/I071099/CCWORKPLACE/9wayWIKI/raw/sap_docs/select-for-all-entries-seed.md"
```

Expected: 文件存在，非零字节。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add raw/sap_docs/select-for-all-entries-seed.md && \
git commit -m "feat: add raw seed excerpt (SELECT FAE + BAPI commit + string template)"
```

Expected: 一个 commit，只含 raw seed 文件。

---

### Task 22: 写入 `wiki/sources/` 摘要页

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/wiki/sources/summary-select-for-all-entries-seed.md`

- [ ] **Step 1: 计算源文件 hash（供 frontmatter 引用）**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
python -c "import hashlib; print('sha256:' + hashlib.sha256(open('raw/sap_docs/select-for-all-entries-seed.md','rb').read()).hexdigest())"
```

Expected: 输出形如 `sha256:abc123...`。**记录该值**，Step 2 要用。

- [ ] **Step 2: 写 source summary**

Write to `wiki/sources/summary-select-for-all-entries-seed.md`（把 `sha256:...` 替换为 Step 1 的实际值）:

```markdown
---
type: source
title: "SELECT FOR ALL ENTRIES seed excerpt"
slug: summary-select-for-all-entries-seed
source_file: raw/sap_docs/select-for-all-entries-seed.md
source_hash: sha256:REPLACE_WITH_ACTUAL_HASH_FROM_STEP_1
lang: mixed
date_published: null
date_ingested: 2026-07-01
key_claims:
  - "SELECT ... FOR ALL ENTRIES 在源表为空时会读取全表"
  - "结果集自动去重"
  - "自 4.6C 起可用；7.40 明确了去重行为"
  - "BAPI 修改数据必须紧跟 BAPI_TRANSACTION_COMMIT"
  - "7.40+ 起字符串模板 `|{ }|` 优于 CONCATENATE"
extracted_identifiers_count: 6
pages_derived: "[[R-SELECT-FAE-001]], [[R-BAPI-COMMIT-001]], [[R-STRING-CONCAT-MODERN-001]], [[MARA]], [[BAPI_MATERIAL_SAVEDATA]], [[select-for-all-entries]]"
confidence: high
---

# SELECT FOR ALL ENTRIES — Source Summary

## Overview

本页是 `raw/sap_docs/select-for-all-entries-seed.md` 的结构化摘要。原文是 SAP Help 
关于 `SELECT ... FOR ALL ENTRIES` 的公开文档摘录 + 通用内部编码规范混合，脱敏后作为
9wayWIKI 首版 seed 素材。

## Extracted Identifiers

- Table: `MARA`（字段 `MATNR` / `MTART` / `MEINS`）
- Keywords: `SELECT`, `FOR ALL ENTRIES`, `IS NOT INITIAL`
- FMs: `BAPI_TRANSACTION_COMMIT`, `BAPI_TRANSACTION_ROLLBACK`, `BAPI_MATERIAL_SAVEDATA`
- Releases: 4.6C, 7.40
- String template syntax: `|{ }|`

## Key Claims（中文一行一条）

参见 frontmatter `key_claims`。

## Derived Pages

参见 frontmatter `pages_derived`。所有下游页面均由本源材料直接支撑。
```

- [ ] **Step 3: 校验 frontmatter**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.validate_frontmatter ../wiki/sources/
```

Expected: 输出 `[OK] frontmatter: 1 pages scanned, 0 errors`。 
如果报错"REPLACE_WITH_ACTUAL_HASH"，说明 Step 2 没有替换 hash —— 回去修。

- [ ] **Step 4: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add wiki/sources/summary-select-for-all-entries-seed.md && \
git commit -m "feat: add source summary for SELECT FAE seed excerpt"
```

Expected: 一个 commit，只含 sources 摘要。

---

### Task 23: 写入 `wiki/api/MARA.md`

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/wiki/api/MARA.md`

- [ ] **Step 1: 写 MARA api 页**

Write to `wiki/api/MARA.md`:

```markdown
---
type: api
kind: table
name: MARA
release_min: 4.6
transactional: false
package: null
fields:
  - {name: MATNR, type: "CHAR 40", key: true, description: "物料号"}
  - {name: MTART, type: "CHAR 4", key: false, description: "物料类型"}
  - {name: MEINS, type: "UNIT 3", key: false, description: "基本计量单位"}
common_mistakes:
  - "把 MATNR 当作纯数字处理 —— 它是 CHAR，前导零有意义"
  - "读取时不加 CLIENT，跨集团错取数据（SELECT 默认加 MANDT）"
related_rules: "[[R-SELECT-FAE-001]]"
related_snippets: "[[SNIP-STRING-TEMPLATE-001]]"
sources: "[[summary-select-for-all-entries-seed]]"
extension_points: []
consumer_constraints_expected: []
confidence: high
---

# MARA — Material Master (General Data)

物料主数据主表，一物料一行。

## 用途

物料级不区分工厂/存储位置的通用属性。工厂级见 `MARC`，仓储级见 `MARD`。

## 典型调用

参见 [[SNIP-STRING-TEMPLATE-001]]。
```

- [ ] **Step 2: 校验**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.validate_frontmatter ../wiki/api/ && \
python -m validators.validate_release ../wiki/api/
```

Expected: 两条都 0 errors。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add wiki/api/MARA.md && \
git commit -m "feat: add api page for MARA (material master table)"
```

---

### Task 24: 写入 `wiki/api/BAPI_MATERIAL_SAVEDATA.md`

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/wiki/api/BAPI_MATERIAL_SAVEDATA.md`

- [ ] **Step 1: 写 BAPI api 页**

Write to `wiki/api/BAPI_MATERIAL_SAVEDATA.md`:

```markdown
---
type: api
kind: bapi
name: BAPI_MATERIAL_SAVEDATA
release_min: 4.6
importing:
  - {name: HEADDATA, type: "BAPIMATHEAD", optional: false, default: null}
  - {name: CLIENTDATA, type: "BAPI_MARA", optional: true, default: null}
  - {name: CLIENTDATAX, type: "BAPI_MARAX", optional: true, default: null}
exporting:
  - {name: RETURN, type: "BAPIRET2", optional: false, default: null}
changing: []
tables:
  - {name: MATERIALDESCRIPTION, type: "BAPI_MAKT", optional: true, default: null}
returning: null
raises: []
transactional: true
requires_commit: "[[BAPI_TRANSACTION_COMMIT]]"
package: null
fields: []
common_mistakes:
  - "调用后未跟 BAPI_TRANSACTION_COMMIT —— 修改被丢弃"
  - "只填 CLIENTDATA 不填 CLIENTDATAX —— X 结构标志位缺失，字段不写入"
  - "忽略 RETURN 表中的 TYPE='E' 消息，误以为成功"
related_rules: "[[R-BAPI-COMMIT-001]]"
related_snippets: "[[SNIP-BAPI-COMMIT-001]]"
sources: "[[summary-select-for-all-entries-seed]]"
extension_points: []
consumer_constraints_expected: []
confidence: high
---

# BAPI_MATERIAL_SAVEDATA

创建或更新物料主数据。

## 用途

事务性 BAPI，写入 `MARA` / `MAKT` 等表。必须在同一 LUW 内调用 
`[[BAPI_TRANSACTION_COMMIT]]` 提交，否则修改回滚。

## 典型调用

参见 [[SNIP-BAPI-COMMIT-001]]。
```

- [ ] **Step 2: 校验**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.validate_frontmatter ../wiki/api/ && \
python -m validators.validate_release ../wiki/api/
```

Expected: 0 errors。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add wiki/api/BAPI_MATERIAL_SAVEDATA.md && \
git commit -m "feat: add api page for BAPI_MATERIAL_SAVEDATA"
```

---

### Task 25: 写入 `wiki/rules/R-SELECT-FAE-001.md`

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/wiki/rules/R-SELECT-FAE-001.md`

- [ ] **Step 1: 写 rule**

Write to `wiki/rules/R-SELECT-FAE-001.md`:

```markdown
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
```

- [ ] **Step 2: 校验**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.validate_frontmatter ../wiki/rules/
```

Expected: 0 errors。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add wiki/rules/R-SELECT-FAE-001.md && \
git commit -m "feat: add rule R-SELECT-FAE-001 (guard FAE with IS NOT INITIAL)"
```

---

### Task 26: 写入 `wiki/rules/R-BAPI-COMMIT-001.md`

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/wiki/rules/R-BAPI-COMMIT-001.md`

- [ ] **Step 1: 写 rule**

Write to `wiki/rules/R-BAPI-COMMIT-001.md`:

```markdown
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
detection: "grep -nE '^\\s*CALL FUNCTION\\s+.BAPI_' *.abap  # 检查每处后续是否有 BAPI_TRANSACTION_COMMIT"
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
```

- [ ] **Step 2: 校验**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.validate_frontmatter ../wiki/rules/
```

Expected: 0 errors。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add wiki/rules/R-BAPI-COMMIT-001.md && \
git commit -m "feat: add rule R-BAPI-COMMIT-001 (commit after data-changing BAPI)"
```

---

### Task 27: 写入 `wiki/rules/R-STRING-CONCAT-MODERN-001.md`

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/wiki/rules/R-STRING-CONCAT-MODERN-001.md`

- [ ] **Step 1: 写 rule**

Write to `wiki/rules/R-STRING-CONCAT-MODERN-001.md`:

```markdown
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
detection: "grep -nE '^\\s*CONCATENATE\\s' *.abap  # 每处判断能否改写为 |...{ }...|"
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
```

- [ ] **Step 2: 校验**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.validate_frontmatter ../wiki/rules/
```

Expected: 3 pages, 0 errors。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add wiki/rules/R-STRING-CONCAT-MODERN-001.md && \
git commit -m "feat: add rule R-STRING-CONCAT-MODERN-001 (prefer templates on 7.40+)"
```

---

### Task 28: 写入 `wiki/snippets/SNIP-BAPI-COMMIT-001.md`（含空槽）

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/wiki/snippets/SNIP-BAPI-COMMIT-001.md`

- [ ] **Step 1: 写 snippet**

Write to `wiki/snippets/SNIP-BAPI-COMMIT-001.md`:

```markdown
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
```

- [ ] **Step 2: 校验 —— 特别关注 extensions**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.validate_frontmatter ../wiki/snippets/ && \
python -m validators.validate_extensions ../wiki/snippets/ && \
python -m validators.validate_release ../wiki/snippets/ && \
python -m validators.validate_ztokens ../wiki/snippets/
```

Expected: 全部 0 errors。 
特别：`validate_extensions` 应确认 body 里的 `{{ext:logging_class}}` 与 frontmatter 
`extension_points` 里的 `key: logging_class` 完全对齐。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add wiki/snippets/SNIP-BAPI-COMMIT-001.md && \
git commit -m "feat: add snippet SNIP-BAPI-COMMIT-001 with logging_class ext slot"
```

---

### Task 29: 写入 `wiki/snippets/SNIP-STRING-TEMPLATE-001.md`

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/wiki/snippets/SNIP-STRING-TEMPLATE-001.md`

- [ ] **Step 1: 写 snippet**

Write to `wiki/snippets/SNIP-STRING-TEMPLATE-001.md`:

```markdown
---
type: snippet
id: SNIP-STRING-TEMPLATE-001
title: "Build material description message using string template"
release_min: 7.40
style: modern
depends_on: "[[MARA]]"
enforces_rules: "[[R-STRING-CONCAT-MODERN-001]]"
inputs:
  - {name: iv_matnr, type: "MATNR", source: "context"}
  - {name: iv_reason, type: "STRING", source: "user"}
outputs:
  - {name: rv_msg, type: "STRING"}
extension_points: []
consumer_constraints_expected: []
confidence: high
---

# Build material description message

## 说明

用 7.40 字符串模板构造多变量消息串。演示：内联表达式 + 数字格式化。

## Code

```abap
DATA: lv_count TYPE i VALUE 42.

rv_msg = |Material { iv_matnr } not found. Attempted { lv_count NUMBER = USER } lookups. Reason: { iv_reason }|.
```

## Variants

若 release < 7.40，退回 CONCATENATE：

```abap
DATA lv_count_c TYPE string.
lv_count_c = lv_count.
CONCATENATE 'Material' iv_matnr 'not found. Attempted' lv_count_c 'lookups. Reason:' iv_reason
  INTO rv_msg SEPARATED BY space.
```
```

- [ ] **Step 2: 校验**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.validate_frontmatter ../wiki/snippets/ && \
python -m validators.validate_extensions ../wiki/snippets/ && \
python -m validators.validate_release ../wiki/snippets/
```

Expected: 2 pages, 0 errors。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add wiki/snippets/SNIP-STRING-TEMPLATE-001.md && \
git commit -m "feat: add snippet SNIP-STRING-TEMPLATE-001 (string template message)"
```

---

### Task 30: 写入 `wiki/language/select-for-all-entries.md`

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/wiki/language/select-for-all-entries.md`

- [ ] **Step 1: 写 language 页**

Write to `wiki/language/select-for-all-entries.md`:

```markdown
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
```

- [ ] **Step 2: 校验**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.validate_frontmatter ../wiki/language/ && \
python -m validators.validate_release ../wiki/language/
```

Expected: 0 errors。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add wiki/language/select-for-all-entries.md && \
git commit -m "feat: add language page for SELECT FOR ALL ENTRIES"
```

---

### Task 31: 写入 `wiki/patterns/read-material-with-audit.md`

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/wiki/patterns/read-material-with-audit.md`

- [ ] **Step 1: 写 pattern 页**

Write to `wiki/patterns/read-material-with-audit.md`:

```markdown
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
```

- [ ] **Step 2: 校验**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.validate_frontmatter ../wiki/patterns/ && \
python -m validators.validate_extensions ../wiki/patterns/ && \
python -m validators.validate_release ../wiki/patterns/
```

Expected: 0 errors，特别 extensions 校验 pass。

- [ ] **Step 3: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add wiki/patterns/read-material-with-audit.md && \
git commit -m "feat: add pattern read-material-with-audit (FAE + audit logging)"
```

---

### Task 32: 写入 `wiki/pitfalls/PIT-SELECT-FAE-EMPTY-001.md` + 全量 dry-run

**Files:**
- Create: `C:/Users/I071099/CCWORKPLACE/9wayWIKI/wiki/pitfalls/PIT-SELECT-FAE-EMPTY-001.md`

- [ ] **Step 1: 写 pitfall 页**

Write to `wiki/pitfalls/PIT-SELECT-FAE-EMPTY-001.md`:

```markdown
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
```

- [ ] **Step 2: 校验 pitfalls**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.validate_frontmatter ../wiki/pitfalls/
```

Expected: 0 errors。

- [ ] **Step 3: 全量 dry-run（关键验证）**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI/skill" && \
python -m validators.run_all ../wiki/
```

Expected:
- 退出码 0
- 每个 validator 报告 pages scanned > 0（因为 seed 已注入），0 errors
- `validate_crossrefs` 特别验证：`[[R-SELECT-FAE-001]]` / `[[MARA]]` / `[[BAPI_MATERIAL_SAVEDATA]]` / `[[summary-select-for-all-entries-seed]]` / `[[PIT-SELECT-FAE-EMPTY-001]]` / `[[SNIP-BAPI-COMMIT-001]]` / `[[SNIP-STRING-TEMPLATE-001]]` 全部能解析

**如果任何交叉引用 unresolved：** 检查目标文件名与引用 slug 是否一致。修 wiki 内容，不要放宽 validator。

- [ ] **Step 4: 追加 log**

Edit `wiki/log.md`，在文件末尾追加：

```markdown

## [2026-07-01] ingest | seed content 注入完成

- raw/sap_docs/select-for-all-entries-seed.md（1 file）
- wiki/sources: 1 页 (summary-select-for-all-entries-seed)
- wiki/rules: 3 页 (R-SELECT-FAE-001, R-BAPI-COMMIT-001, R-STRING-CONCAT-MODERN-001)
- wiki/snippets: 2 页 (SNIP-BAPI-COMMIT-001, SNIP-STRING-TEMPLATE-001)
- wiki/api: 2 页 (MARA, BAPI_MATERIAL_SAVEDATA)
- wiki/language: 1 页 (select-for-all-entries)
- wiki/patterns: 1 页 (read-material-with-audit)
- wiki/pitfalls: 1 页 (PIT-SELECT-FAE-EMPTY-001)
- run_all validators: 全绿
```

- [ ] **Step 5: Commit**

Run:
```bash
cd "C:/Users/I071099/CCWORKPLACE/9wayWIKI" && \
git add wiki/pitfalls/PIT-SELECT-FAE-EMPTY-001.md wiki/log.md && \
git commit -m "feat: add pitfall PIT-SELECT-FAE-EMPTY-001 and close seed content ingest"
```

Expected: 一个 commit，含 pitfall 页 + log 更新。

---

**Part 5 结束。** 首版 seed 内容全部注入，交叉引用闭环成立，validator 全绿。 
继续 Part 6（示例 task 走通 open→close→promote 全流程 + overview 收尾 + 首版 tag）请打开 `2026-07-01-abap-wiki-part6-task-and-close.md`。
