# 9wayWIKI Overview — 详细版

完整散文，只在 `lint` / `query` 模式下读取。

## 定位

9wayWIKI 是 ABAP AI coding agent 的操作手册。首版聚焦三个高频主题，通过一个完整的
交叉引用闭环验证 schema 可用：

1. `SELECT ... FOR ALL ENTRIES` 的空表守卫与分批
2. BAPI 的 COMMIT/ROLLBACK 事务边界
3. 字符串拼接的 7.40 现代化

## 覆盖域详述

### Open SQL - FOR ALL ENTRIES

- **language 页** [[select-for-all-entries]] 描述语法与语义
- **rule 1** [[R-SELECT-FAE-001]] 强制空表守卫（MUST）
- **rule 2** [[R-SELECT-FAE-BATCH-001]] 建议大驱动表分批（SHOULD, medium confidence）
- **pitfall** [[PIT-SELECT-FAE-EMPTY-001]] 空表拉全表灾难现象
- **pattern** [[read-material-with-audit]] 演示守卫 + 审计的组合

### BAPI Transaction

- **rule** [[R-BAPI-COMMIT-001]] 修改类 BAPI 必跟 COMMIT/ROLLBACK
- **api** [[BAPI_MATERIAL_SAVEDATA]] 精确签名
- **snippet** [[SNIP-BAPI-COMMIT-001]] 含审计日志的完整调用骨架

### String Modernization

- **rule** [[R-STRING-CONCAT-MODERN-001]] 7.40+ 偏好字符串模板
- **snippet** [[SNIP-STRING-TEMPLATE-001]] 内联表达式示例

### Master Data

- **api** [[MARA]] 物料主数据主表

## 已知空缺

- CDS view 层未覆盖（无 api 页）
- BADI / enhancement point 未覆盖
- ALV / list output 未覆盖
- OO ABAP 类设计模式未覆盖
- 权限对象 / authority-check 未覆盖
- BW / SLT / 事件驱动主题未覆盖

## Extension Points 治理

首版只有一个 extension point `logging_class`。跨 snippet 和 pattern 复用。若未来
出现第二个高频 extension point，考虑：
- 是否合并到统一的 `client_infrastructure_pack`
- 还是保持零散命名以便逐个覆盖/禁用

## Confidence 分布

- `high`: 3 rules（FAE 空表、BAPI COMMIT、String 现代化）+ 全部 api / language / pattern / pitfall
- `medium`: 1 rule（FAE 分批阈值 —— 基于内部测量，客户系统实际拐点可能不同）
- `low`: 0

## Sources

首版所有内容溯源到 `[[summary-select-for-all-entries-seed]]` 一份混合源摘要。
未来每加一份 raw 素材应产出对应 `sources/` 摘要页。
