# 数据库 ER 图

基于真实模型定义 `app/db.py`。本库只有一张表，故 ER 图退化为单实体结构。

```
┌─────────────────────────────────────────┐
│                 notes                   │
├─────────────────────────────────────────┤
│ PK  id            INTEGER               │
│     title         VARCHAR(50) NOT NULL  │
│     description   VARCHAR(50) NOT NULL  │
│     created_date  DATETIME NOT NULL     │
│         default = now()                 │
├─────────────────────────────────────────┤
│ INDEX ix_notes_created_date (created_date)  ← 本 fork 新增
└─────────────────────────────────────────┘
```

## 字段来源

| 字段 | 类型 | 约束 | 源码 |
| --- | --- | --- | --- |
| id | Integer | primary_key | `app/db.py` notes 表定义 |
| title | String(50) | nullable=False | 同上（上游为可空，本 fork 收紧） |
| description | String(50) | nullable=False | 同上（上游为可空，本 fork 收紧） |
| created_date | DateTime | default=func.now(), nullable=False | 同上 |

## 说明

- 上游 `notes` 表没有任何索引；本 fork 增加了 `ix_notes_created_date`，用于支撑 `ORDER BY created_date DESC` 的分页查询。
- `title`/`description` 在上游未声明 `nullable=False`，本 fork 收紧为非空，与 Pydantic 层的必填校验保持一致。
