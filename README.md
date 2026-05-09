# 企业主页与内部门户配置平台

**Slogan：让企业首页从静态展示变成可配置、可发布、可追踪的统一入口。**

## 🛠 技术栈
- Frontend: Vue 3 + Vite + Element Plus + Pinia + Axios + Zod
- Backend: Python FastAPI + SQLAlchemy 2.x + Pydantic
- Database: SQLite（文件路径：`backend/data/app.db`）
- Infra: Dockerfile + Nginx

## 🚀 启动指南 (How to Run)
1. 确保 Docker Desktop 已启动。
2. 在项目交付目录执行：`docker build -t item-27-enterprise-portal .`
3. 启动容器：`docker run --rm -p 3027:80 -p 8027:8000 item-27-enterprise-portal`
4. 等待容器启动完成，首次启动会自动创建 SQLite 表结构并写入演示数据。

## 🔗 服务地址 (Services)
- Frontend: http://localhost:3027
- Backend Swagger: http://localhost:8027/docs
- Backend Health: http://localhost:8027/api/health
- Database: SQLite 文件 `backend/data/app.db`

## 🧪 测试账号
- Admin: `admin` / `123456`
- 门户配置员: `portal.editor` / `123456`
- 内容编辑: `content.editor` / `123456`
- 普通员工: `lihua` / `123456`

## 📌 项目摘要
本项目面向企业内部门户、首页配置和业务入口管理场景，提供从首页布局编辑、内容审核发布、员工门户展示到访问统计与历史回滚的完整闭环。配置员可以快速维护横幅公告、快捷入口、导航菜单和内容卡片；管理员可以管理账号与权限；员工访问门户时产生的访问、点击、阅读数据会真实写入 SQLite。

## 🏗️ 系统架构
```mermaid
flowchart LR
  User[企业用户] --> Frontend[Vue 3 门户控制台]
  Frontend --> Nginx[Nginx /api 代理]
  Nginx --> API[FastAPI 服务]
  API --> ORM[SQLAlchemy 2.x]
  ORM --> DB[(SQLite app.db)]
  API --> Seed[启动初始化与演示数据]
```

核心模块职责：
- 认证与权限：登录、注册、个人中心、角色菜单与路由守卫。
- 门户配置：首页基础信息、横幅公告、业务入口、导航菜单、内容卡片。
- 发布与回滚：发布时生成快照，历史版本支持回滚。
- 访问统计：首页访问、入口点击、公告阅读真实写库。
- 用户管理：系统管理员维护用户角色与启用状态。

## 💾 数据设计
```mermaid
erDiagram
  portals ||--o{ portal_cards : contains
  portals ||--o{ quick_actions : contains
  portals ||--o{ banners : contains
  portals ||--o{ navigation_items : contains
  portals ||--o{ publish_histories : snapshots
  portals ||--o{ rollback_logs : records
  users ||--o{ access_stats : creates
  users ||--o{ publish_histories : publishes

  portals {
    int id
    string brand_name
    string slogan
    string status
    int version
  }
  quick_actions {
    int id
    string title
    string action_url
    string status
  }
  publish_histories {
    int id
    int version
    string title
    text snapshot_json
  }
  access_stats {
    int id
    date stat_date
    string event_type
    int count
  }
```

数据库配置：
- Type: SQLite
- Host/Port: 无独立数据库服务
- File: `backend/data/app.db`
- ORM: SQLAlchemy 2.x

## 📷 功能介绍
- 首页布局配置：维护门户名称、标语、介绍、首屏标签与布局模式。
- 业务入口与快捷操作：新增、编辑、删除入口，员工点击后记录访问统计。
- 横幅公告管理：维护公告内容，阅读动作写入统计。
- 导航菜单与内容卡片：支撑员工门户的业务导航与首页内容区。
- 发布历史与回滚：每次发布保留完整快照，可回滚到历史版本。
- 数据看板：今日访问量、快捷入口点击数、公告阅读率、发布次数、回滚次数。

## 🔁 关键实现路径
1. 数据模型设计 -> 2. 启动建表与 Seed -> 3. 鉴权与角色权限 -> 4. 门户配置 API -> 5. 前端门户预览与配置表单 -> 6. 发布快照、统计写库与回滚。

## 📁 项目结构
```text
.
├── README.md                 # 交付文档
├── backend/                  # FastAPI 后端服务
│   ├── app/api/routes/       # 认证、门户、统计、历史、用户接口
│   ├── app/models/           # SQLAlchemy 数据模型
│   ├── app/schemas/          # Pydantic 输入校验
│   ├── app/services/         # 初始化、门户、统计、用户业务逻辑
│   └── data/                 # SQLite 数据文件目录
└── frontend/                 # Vue 3 + Element Plus 前端
    ├── src/api/              # Axios 请求封装与错误去重
    ├── src/components/       # 门户预览组件
    ├── src/layouts/          # 后台应用壳
    ├── src/router/           # 路由守卫与权限控制
    └── src/views/            # 登录、工作台、配置、历史、统计、用户、个人中心
```

## 🔧 Professional Engineering Practices
| 维度 | 已实现内容 |
| --- | --- |
| 日志系统 | 后端使用 Python `logging` 输出结构化启动与异常日志，可通过 `docker compose logs` 查看。 |
| 错误处理 | 后端统一返回 `{code, message, data}`；前端 Axios 拦截器做单一错误提示、2 秒去重与登录过期跳转。 |
| 数据校验 | 后端使用 Pydantic 校验输入；前端使用 Zod 对登录、资料和内容表单做中文提示校验。 |
| 接口设计 | REST 风格 API 覆盖门户配置、发布历史、统计埋点、用户与个人中心。 |
| 生产级特性清单 | 响应式布局、SQLite 持久化、启动自动建表、演示数据、JWT 鉴权、RBAC 菜单、版本快照、Docker 一键部署。 |
