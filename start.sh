#!/bin/bash
# InterviewHub 启动脚本

echo "=== InterviewHub 启动 ==="

# 检查 .env 文件
if [ ! -f .env ]; then
    echo "未找到 .env 文件，正在从 .env.example 创建..."
    cp .env.example .env
    echo "请编辑 .env 文件，填入你的 API Key 和管理员密码"
    exit 1
fi

# 启动后端
echo "启动后端服务..."
python -m backend.main &
BACKEND_PID=$!

# 启动前端
echo "启动前端开发服务器..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "=== InterviewHub 已启动 ==="
echo "前端: http://localhost:5173"
echo "后端: http://localhost:8080"
echo ""
echo "按 Ctrl+C 停止所有服务"

# 捕获退出信号
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM

# 等待
wait
