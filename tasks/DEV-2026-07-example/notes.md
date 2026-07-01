# Investigation Notes — DEV-2026-07-example

## 2026-07-01

**Q1: 为什么 FAE 在驱动表很大时会退化？**

FAE 在 DB 侧被展开成 `WHERE (a,b) IN ((...), (...), (...))` 的巨型 IN 列表。 
超过 profile parameter `rsdb/max_blocking_factor` 会分批发多次 SELECT，然后 
merge 结果。分批阈值默认 5 (Oracle) / 10 (HANA)，每批发送一次网络 round-trip。 
驱动表 10000 行 → 2000 次 round-trip → 延迟累积。

**Q2: 阈值定多少？**

- 观测：< 500 行几乎无差异
- 观测：500–2000 行开始能测出差异
- 观测：> 5000 行明显退化
- **保守值：1000 行**，可通过 tenant_ctx 覆盖

**Q3: 分批实现能否复用现有 snippet？**

现有 [[SNIP-BAPI-COMMIT-001]] 和 [[SNIP-STRING-TEMPLATE-001]] 都不涉及批量循环，
需要一个新 snippet。

## 结论

- 建一条 rule：`R-SELECT-FAE-BATCH-001`（SHOULD）—— 驱动表可能超过阈值时分批
- 建一个 snippet：留待后续，本 task 只涉及 rule
- 阈值放在 rule 正文，通过 `consumer_constraints_expected` 声明可覆盖
