# 9wayWIKI

**给 AI 写 ABAP 代码用的知识仓库。**

## 快速开始

**你是 AI coding agent：**
1. 读 `CLAUDE.md` 了解工具目录与 orchestration
2. 调用 `assemble_context(coding_context)` 获取结构化知识包
3. 把知识包注入你的代码生成上下文

**你是人类开发者：**
1. 读 `purpose.md` 了解项目定位
2. 读 `wiki/index.md` 浏览已有内容
3. 用中文自然语言提问：`query "SELECT FOR ALL ENTRIES 什么时候会性能坍塌？"`

**你是 wiki 维护者：**
1. 把新素材放进 `raw/{sap_docs|internal_docs|abap_src|logs}/`
2. 执行 `ingest raw/xxx.pdf`
3. 定期跑 `lint` 检查一致性

## 目录导览

| 目录 | 用途 |
|---|---|
| `raw/` | 不可修改的原始素材（SAP 文档、内部规范、脱敏源码、dump） |
| `wiki/rules/` | MUST/SHOULD 规则，AI 自检用 |
| `wiki/snippets/` | 可粘贴骨架代码，含 `{{ext:xxx}}` 空槽 |
| `wiki/api/` | 精确签名（FM/BAPI/CDS/表） |
| `wiki/language/` | ABAP 语言构造用法与陷阱 |
| `wiki/patterns/` | 高阶多步组合模式 |
| `wiki/pitfalls/` | 具名反模式（诊断+修复） |
| `wiki/sources/` | 每个 ingest 的源摘要（可审计） |
| `wiki/syntheses/` | 跨源综合（query 或 task 落地） |
| `tasks/` | 开发任务（open→close→promote） |
| `skill/validators/` | Python 校验脚本 |
| `docs/superpowers/` | 设计规格与实施计划 |

## 核心哲学

1. **DRY** — 每个事实只在一处写，其余交叉引用
2. **反幻觉** — 硬事实（表/FM/CDS/事务码/SAP Note）必须逐字来源
3. **LLM-native** — 结构化 frontmatter 优先，散文次之
4. **英文骨架 + 中文肉** — 术语保英文，解释用中文
5. **通用 + 空槽** — wiki 不存客户数据，客户变量走 Extension Points

## 反幻觉硬规则（摘要）

- `api/` 签名的每个字段名/类型必须在 `identifiers.json` 找到
- `wiki/**` 里禁止出现具名 `Z*` / `Y*` 标识符（除非明确标注"示例"）
- 任何 `{{ext:xxx}}` 空槽必须在 frontmatter `extension_points` 声明
- `snippets/` `api/` `language/` `patterns/` 页必须有 `release_min`

详见 `CLAUDE.md` 第 6 节。

## 环境要求

- Python 3.10+
- `pip install pyyaml pytest`
- Windows Git Bash 或 Linux/macOS shell

## 常用命令

```bash
# 跑所有 validator
python -m validators.run_all wiki/

# 跑单类 validator
python -m validators.validate_frontmatter wiki/rules/
python -m validators.validate_crossrefs wiki/
python -m validators.validate_ztokens wiki/

# 单元测试
cd skill && pytest validators/tests/
```

## 版本

首版：2026-07-01（骨架 + seed content + 一个走通全流程的示例 task）
