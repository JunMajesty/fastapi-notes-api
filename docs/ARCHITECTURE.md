# 系统架构简图

基于真实调用链：`app/main.py` → 路由 → CRUD → 数据库。

```
       HTTP 请求
           │
           ▼
   ┌───────────────────┐
   │  FastAPI (main)   │  lifespan: 建表 + 连接数据库
   └─────────┬─────────┘
             │ include_router
     ┌───────┴────────┐
     ▼                ▼
 /ping 路由        /notes 路由
 (ping.py)         (notes.py)
                      │ 参数校验(Pydantic)
                      ▼
                 app/api/crud.py
              (post/get/get_all/count/put/delete)
                      │
                      ▼
              databases 查询构造器
                      │
                      ▼
                 SQLite (aiosqlite)
```

## 分层说明

1. **应用层**：`app/main.py`，负责 lifespan 生命周期与路由注册。
2. **路由层**：`app/api/ping.py`、`app/api/notes.py`，负责 HTTP 语义、参数校验、状态码。
3. **Schema 层**：`app/api/models.py`，Pydantic 模型，负责请求校验与响应序列化。
4. **CRUD 层**：`app/api/crud.py`，封装所有数据库查询。
5. **数据层**：`app/db.py`，表定义、索引、数据库连接。

此分层沿用上游结构；本 fork 未改变分层，只替换数据库实现并在 CRUD 层加入分页与计数。
