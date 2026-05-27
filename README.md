# 校园电动车管理系统

基于 **Vue 3 + FastAPI + SQLite** 的校园电动车管理平台，支持车辆登记审核、违规管理、通知推送、数据统计等功能。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Vite + Pinia + Vue Router + Tailwind CSS + Axios |
| 后端 | FastAPI + SQLAlchemy + Pydantic + JWT + bcrypt |
| 数据库 | SQLite |
| 语言 | Python 3.12+ / JavaScript (ES Module) |

## 项目结构

```
School_Bike_Admin_Master/
├── frontend/                  # 前端项目
│   ├── src/
│   │   ├── api/               # API 请求封装
│   │   ├── router/            # 路由配置
│   │   ├── stores/            # Pinia 状态管理
│   │   └── views/             # 页面组件
│   ├── index.html
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── package.json
├── backend/                   # 后端项目
│   ├── app/
│   │   ├── models/            # 数据库模型
│   │   ├── schemas/           # Pydantic 数据校验
│   │   ├── routers/           # API 路由
│   │   ├── services/          # 业务逻辑（认证等）
│   │   ├── config.py          # 配置
│   │   ├── database.py        # 数据库连接
│   │   ├── dependencies.py    # 依赖注入（鉴权中间件）
│   │   └── main.py            # 应用入口
│   ├── uploads/               # 上传文件目录（运行时自动创建）
│   ├── requirements.txt
│   └── run.py                 # 启动脚本
└── .gitignore
```

## 功能模块

### 普通用户（driver）
- 车辆登记：提交电动车信息（品牌、颜色、车牌号、照片等）
- 我的车辆：查看登记车辆及审核状态
- 我的违规：查看个人违规记录
- 通知中心：接收系统通知

### 管理员（admin）
- 用户管理：用户的增删改查、批量导入
- 审核管理：审核待处理的车辆登记申请
- 已审核车辆：查看、管理所有已通过车辆，支持导出 Excel
- 违规管理：添加、编辑违规记录
- 通知管理：系统通知的创建与管理
- 数据统计：违规趋势、车辆统计等数据可视化
- 系统设置：停放区域、违规类型、基础信息配置

## 快速开始

### 环境要求
- Python 3.12+
- Node.js 18+

### 1. 启动后端

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动服务 (默认端口 8001)
python run.py
```

首次启动会自动创建 SQLite 数据库和默认管理员账号。

### 2. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器 (默认端口 5173)
npm run dev
```

### 3. 访问系统

浏览器打开 `http://localhost:5173`，使用以下账号登录：

| 角色 | 账号 | 密码 |
|------|------|------|
| 管理员 | admin | admin123 |

> 首次登录后可自行注册普通用户账号，或通过管理员后台批量导入。

## API 文档

后端启动后访问 `http://localhost:8001/docs` 可查看 Swagger 自动生成的 API 文档。

## 注意事项

- 本项目为 Demo 演示用途，`config.py` 中的默认密钥和密码仅供本地开发使用
- 生产环境请通过环境变量 `SECRET_KEY` 设置安全的 JWT 签名密钥
- `backend/uploads/` 目录下的上传文件已通过 `.gitignore` 排除，不会提交到仓库
