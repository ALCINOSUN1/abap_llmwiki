# skill/ — 复用脚本

本目录集中放置**agent 与人类都可复用**的辅助脚本。

## 结构

```
skill/
├── README.md                    # 本文件
├── list_raw_ingest_status.py    # 列出 raw/ 下每个源文件的 ingest 状态
└── validators/                  # 校验脚本（详见 validators/README 或 CLAUDE.md 第 8.E 节）
    ├── page_loader.py
    ├── schemas.py
    ├── validate_frontmatter.py
    ├── validate_crossrefs.py
    ├── validate_extensions.py
    ├── validate_ztokens.py
    ├── validate_release.py
    ├── run_all.py
    ├── requirements.txt
    ├── pytest.ini
    └── tests/
```

## 安装依赖

```bash
python -m pip install -r skill/validators/requirements.txt
```

## 常用调用

**列出 raw/ 素材的 ingest 状态：**
```bash
python skill/list_raw_ingest_status.py
```

**跑全部 validator：**
```bash
python -m validators.run_all wiki/
```

**跑单元测试：**
```bash
cd skill && pytest validators/tests/ -v
```

## 添加新脚本的约定

- 纯 Python 3.10+，只依赖 `requirements.txt` 里列出的包
- 每个脚本必须支持 `python -m` 或直接 `python skill/xxx.py` 调用
- 每个脚本必须有 module-level docstring 说明用途与输入输出
- 新增依赖必须同步更新 `validators/requirements.txt` 并在此文档提及
