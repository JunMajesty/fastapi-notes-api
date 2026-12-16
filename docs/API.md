# API 接口文档

基于真实路由定义（`app/api/notes.py`、`app/api/ping.py`）。基础路径 `/`，所有请求/响应为 JSON。

| 方法 | 路径 | 说明 | 成功状态 |
| --- | --- | --- | --- |
| GET | `/ping` | 健康检查 | 200 |
| POST | `/notes/` | 新建笔记 | 201 |
| GET | `/notes/` | 列出笔记（分页） | 200 |
| GET | `/notes/meta/count` | 笔记总数（本 fork 新增） | 200 |
| GET | `/notes/{id}/` | 按 ID 读取笔记 | 200 / 404 |
| PUT | `/notes/{id}/` | 更新笔记 | 200 / 404 |
| DELETE | `/notes/{id}/` | 删除笔记 | 200 / 404 |

## Schema

`NoteSchema`（请求体）：
- `title`: string，长度 3–50，必填
- `description`: string，长度 3–50，必填

`NoteDB`（响应体）：`id:int`、`title`、`description`、`created_date:datetime|null`

## 分页参数（`GET /notes/`）

- `limit`: 1–1000，默认 100
- `offset`: ≥0，默认 0

## 校验行为（来自测试实测）

- `title` 少于 3 字符 → 422
- `description` 少于 3 字符 → 422
- `id = 0` 或负数 → 422
- 不存在的 `id` → 404，`{"detail": "Note not found"}`

完整交互式文档由 FastAPI 在 `/docs` 自动生成。
