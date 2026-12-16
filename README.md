# fastapi-notes-api

基于真实开源项目 [`testdrivenio/fastapi-crud-async`](https://github.com/testdrivenio/fastapi-crud-async) 的 fork 改造，用于展示后端工程能力：读懂源码、定位问题、做可验证的改进、编写集成测试、生成文档与压测数据。

- 上游作者：testdriven.io
- 上游许可证：MIT（见 `LICENSE`）
- 本仓库保留上游 MIT 许可证原文与版权声明
- 上游的架构与接口形态归功于原作者；本仓库的改动清单见下文

## 为什么改造

上游项目有三个真实存在的局限（均可在上游源码中核对）：

| 项目 | 上游 | 本 fork | 原因 |
| --- | --- | --- | --- |
| 数据库 | PostgreSQL + asyncpg + psycopg2 | SQLite + aiosqlite | 上游需要外部数据库，本地无法零配置复现 |
| 启动钩子 | `@app.on_event` | lifespan 上下文管理器 | 前者在当前 FastAPI 已废弃 |
| 列表查询 | `SELECT *`，无 LIMIT | 服务端分页 `limit`/`offset` | 无界查询，数据量增大后延迟线性上升 |
| 测试 | 全部 monkeypatch，无真实 SQL | 真实 SQLite 集成测试 | mock 无法发现真实查询层缺陷 |
| 索引 | `created_date` 无索引 | 加索引 | 支持按时间倒序的分页查询 |

## 本地运行

```bash
pip install fastapi uvicorn databases aiosqlite sqlalchemy httpx pytest pytest-cov
uvicorn app.main:app --reload
```

- 接口文档：`http://localhost:8000/docs`
- 健康检查：`GET /ping`

## 复现验证

```bash
# 测试与覆盖率
python -m pytest tests/ --cov=app --cov-report=term-missing -q

# 压测对比（无分页 vs 分页）
python scripts/benchmark.py
```

## 已验证结果

- 9 个集成测试全部通过，覆盖率 98%（91 语句，2 未覆盖），详见 `docs/coverage_report.txt`
- 5 万行数据下，无分页全表查询 159.355 ms，分页 LIMIT 20 为 0.411 ms，约 388 倍，详见 `docs/benchmark_raw.txt`
- 数字来自本机实际运行，只代表该次运行环境

## 文档

- `docs/API.md` — 接口文档
- `docs/ERD.md` — 数据库 ER 图
- `docs/ARCHITECTURE.md` — 系统架构简图
- `docs/PERFORMANCE.md` — 性能对比与说明
