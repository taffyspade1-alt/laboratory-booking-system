# 实验室预约系统

一套基于 Vue 3 + FastAPI + PostgreSQL 的实验室预约管理系统，支持学生端预约与管理端审核，提供本地运行与 Docker Compose 一键编排两种启动方式。

## 一、环境要求

| 组件 | 版本要求 | 说明 |
|---|---|---|
| Python | 3.11+（推荐 3.13） | 后端运行时 |
| Node.js | 18+（推荐 22） | 前端构建 |
| PostgreSQL | 15+（推荐 17） | 本地运行模式需要 |
| Docker Desktop | 4.74+ | 一键编排模式需要 |
| Docker Compose | v2+ | 随 Docker Desktop 安装 |

## 二、快速启动

### 方式 A：Docker Compose 一键启动（推荐）

```bash
git clone https://github.com/taffyspade1-alt/laboratory-booking-system.git
cd laboratory-booking-system
docker compose up -d --build
```

> 若已下载源码压缩包，解压后进入解压目录（其下的 `docker-compose.yml` 所在目录）执行 `docker compose up -d --build` 即可，目录名可任意。

- 前端：http://localhost:8080
- 后端 API 文档：http://localhost:8000/docs
- 数据库：localhost:5433（容器内部 5432）
- 首次启动会自动执行 `database/init.sql`（建表 + 种子数据）

停止与清理：

```bash
docker compose down          # 停止（保留数据卷）
docker compose down -v       # 停止并删除数据卷（重置数据库）
```

### 方式 B：本地运行（不使用 Docker）

**1. 初始化数据库**

```bash
psql -U postgres -f database/init.sql
```

脚本会创建 `lab_reservation` 数据库、4 张表、约束索引及种子数据。

**2. 启动后端**

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

如需修改数据库连接，设置环境变量 `DATABASE_URL`，例如：

```bash
export DATABASE_URL=postgresql://postgres:你的密码@localhost:5432/lab_reservation
```

**3. 启动前端**

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173（Vite 已配置 `/api` 代理到 localhost:8000）。

## 三、账号说明

系统初始包含 1 个管理员账号与 3 个学生账号。出于安全考虑，**账号密码不在前端页面或本 README 中展示**。

完整账号清单、添加新账号的方法（管理端界面 / SQL / 注册接口）及账号维护说明，见 **[docs/账号信息.md](docs/账号信息.md)**。

> 生产环境部署前请务必修改初始密码哈希与 `SECRET_KEY`。

## 四、功能清单

### 学生端

| 功能 | 前端位置 | 对应 API |
|---|---|---|
| 用户登录 | 登录页 | `POST /api/auth/login` |
| 实验室列表（搜索/筛选/分页） | 实验室列表 | `GET /api/labs` |
| 实验室详情（含设备清单） | 实验室详情 | `GET /api/labs/{id}` |
| 实验室预约 | 实验室详情 → 提交预约 | `POST /api/reservations` |
| 我的预约 | 我的预约 | `GET /api/reservations/mine` |
| 取消预约 | 我的预约 → 取消 | `POST /api/reservations/{id}/cancel` |

### 管理端

| 功能 | 前端位置 | 对应 API |
|---|---|---|
| 实验室管理（增删改查） | 管理后台 → 实验室管理 | `/api/labs` |
| 设备管理（增删改查） | 管理后台 → 设备管理 | `/api/equipment` |
| 预约审核（通过/拒绝/完成/取消） | 管理后台 → 预约审核 | `/api/reservations/{id}/review` 等 |
| 用户管理（增删改查、启停） | 管理后台 → 用户管理 | `/api/users` |

### 核心业务规则

- **时段冲突校验**：同一实验室同一天，时间区间重叠且状态为待审核/已通过的预约互斥
- **容量校验**：预约人数不得超过实验室容量
- **设备数量校验**：预约人数不得超过实验室可用设备的最小数量
- **状态流转**：`pending → approved/rejected → completed/cancelled`；取消后自动释放时段
- **审核留痕**：记录审核意见、审核人、审核时间

## 五、项目结构

```
laboratory-booking-system/
├── database/init.sql          # 完整数据库脚本（建表/约束/索引/种子数据）
├── backend/
│   ├── app/
│   │   ├── api/routers/       # 路由层：接收请求、调用服务、返回响应
│   │   ├── services/          # 业务层：预约规则、冲突校验、状态流转
│   │   ├── models/            # ORM 模型层：表映射、字段、关系
│   │   ├── schemas/           # Pydantic 模型层：请求/响应校验
│   │   ├── core/              # 配置、安全工具、异常定义
│   │   └── db/                # 数据库连接、依赖注入
│   ├── main.py                # FastAPI 入口
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/               # Axios 实例 + 拦截器 + 接口封装
│   │   ├── router/            # Vue Router 4 路由与权限守卫
│   │   ├── stores/            # Pinia 状态管理
│   │   ├── views/student/     # 学生端页面
│   │   ├── views/admin/       # 管理端页面
│   │   └── layouts/           # 主布局
│   ├── Dockerfile
│   └── nginx.conf
├── docs/
│   ├── openapi.json           # 后端接口文档（FastAPI 自动生成）
│   ├── 账号信息.md             # 管理员/学生账号清单与添加方法
│   └── 答辩演示材料.md         # 结课答辩材料
├── docker-compose.yml
└── README.md
```

## 六、接口文档

- Swagger UI：http://localhost:8000/docs
- ReDoc：http://localhost:8000/redoc
- OpenAPI JSON：`docs/openapi.json`（已导出，可离线查看）

所有业务接口均为 Bearer JWT 认证，先调用 `POST /api/auth/login` 获取 token，在 Swagger 页面点击 Authorize 填入即可调试。

## 七、常见问题

- **端口冲突**：本机已装 PostgreSQL 会占用 5432，Compose 已将容器数据库映射到 5433。
- **Docker 启动失败（daemon.json Access denied）**：删除 `C:\Users\<用户>\.docker\daemon.json` 后重启 Docker Desktop，会自动重建。
- **忘记密码**：重新执行 `database/init.sql` 重置数据库（会清空所有数据）。
