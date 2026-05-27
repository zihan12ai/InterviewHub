# InterviewHub

从真实面经中积累题库，用 AI 辅导学习。

## 功能特性

- **面经提取**：粘贴面经文本，AI 自动提取面试题目并生成参考答案
- **智能去重**：相似题目自动合并，追踪题目出现频率
- **AI 辅导**：每道题都有 AI 助手，可以分析考点、解释知识、优化答案、模拟面试
- **分类管理**：自定义标签和分类，灵活组织题库
- **权限控制**：管理员可编辑，普通用户只读

## 技术栈

- **后端**：Python + FastAPI + SQLite
- **前端**：React + TypeScript + Tailwind CSS + Vite
- **LLM**：支持 OpenAI、Anthropic、DeepSeek 等 OpenAI 兼容 API

## 快速开始

### Windows 用户

1. 双击 `start.bat` 一键启动
2. 打开浏览器访问 http://localhost:5173
3. 使用默认管理员密码 `admin123` 登录

### 手动启动

#### 1. 配置环境变量

```bash
# .env 文件已配置好，如需修改请编辑
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o
ADMIN_PASSWORD=admin123
```

#### 2. 启动后端

```bash
# 安装 Python 依赖（使用 uv）
uv venv .venv --python 3.12
uv pip install -r requirements.txt
uv pip install pyyaml

# 启动后端服务
.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8080
```

#### 3. 启动前端

```bash
cd frontend
npm install
npx vite --host 127.0.0.1 --port 5173
```

## 项目结构

```
InterviewHub/
├── backend/
│   ├── main.py          # FastAPI 入口
│   ├── db.py            # SQLite 数据库层
│   ├── llm.py           # LLM 万能适配器
│   ├── models.py        # 数据模型
│   ├── auth.py          # 认证模块
│   ├── routers/
│   │   ├── questions.py # 题库 CRUD
│   │   ├── extract.py   # 面经提取
│   │   ├── categories.py# 分类管理
│   │   ├── chat.py      # AI 对话
│   │   └── auth.py      # 登录认证
│   └── extractors/
│       └── text.py      # 文本处理
├── frontend/
│   ├── src/
│   │   ├── pages/       # 页面组件
│   │   ├── components/  # 通用组件
│   │   └── lib/         # API 客户端
│   └── dist/            # 构建产物
├── data/                # 数据库文件
├── .env                 # 环境变量
├── start.bat            # Windows 启动脚本
├── stop.bat             # Windows 停止脚本
└── config.yaml          # 配置文件
```

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/auth/login | 登录 |
| GET | /api/questions | 题库列表 |
| GET | /api/questions/:id | 题目详情 |
| POST | /api/questions | 创建题目 |
| PUT | /api/questions/:id | 更新题目 |
| DELETE | /api/questions/:id | 删除题目 |
| POST | /api/extract | 提取面经 |
| GET | /api/categories | 分类列表 |
| GET | /api/tags | 标签列表 |
| POST | /api/chat/stream | AI 对话（流式） |

## 使用流程

1. 双击 `start.bat` 启动服务
2. 打开浏览器访问 http://localhost:5173
3. 点击右上角"登录"，输入管理员密码 `admin123`
4. 在"提取面经"页面粘贴面试文本
5. AI 自动提取题目并生成答案
6. 在题库页面浏览、筛选、学习
7. 点击题目进入详情，使用 AI 辅导功能

## 停止服务

双击 `stop.bat` 或关闭命令行窗口。
