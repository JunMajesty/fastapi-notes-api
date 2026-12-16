# 性能对比与说明

原始数据见 `docs/benchmark_raw.txt`，脚本见 `scripts/benchmark.py`。

## 测试设计

- 数据：真实的 SQLite 磁盘库，`notes` 表 50000 行。
- 对比对象：
  - 上游形态：`SELECT * FROM notes`，无 LIMIT（对应上游 `get_all()`）。
  - fork 形态：`SELECT ... ORDER BY created_date DESC, id DESC LIMIT 20`。
- 方法：每种查询预热一次，随后各执行 50 次，取中位数。使用同步 SQLAlchemy engine 执行真实 SQL 并 `fetchall()`。

## 实测结果（本机本次运行）

| 查询 | 中位耗时 |
| --- | --- |
| 上游无分页全表查询 | 159.355 ms |
| fork 分页 LIMIT 20 | 0.411 ms |
| 加速比 | 387.96x |

## 说明与边界

- 结论成立的前提：表数据量足够大（本次 5 万行）。行数很少时，分页与全表查询的差距会缩小。
- 这是查询层面的微基准，不等于端到端 HTTP 延迟；网络、序列化等开销未计入。
- 数字来自本机单次运行，不同硬件/SQLite 版本会有差异，复现命令见 README。
- 索引 `ix_notes_created_date` 服务于排序分页；本次基准主要体现 LIMIT 的作用，索引的独立收益未单独隔离测量，此处不作量化断言。
