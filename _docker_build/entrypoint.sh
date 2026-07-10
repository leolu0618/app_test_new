#!/usr/bin/env bash
# 容器启动:同时拉起 适配层 + 后端 + 前端(serve build 产物)
set -e

# Xvfb 虚拟显示(给 Chrome 用,headless 也建议挂)
Xvfb :99 -screen 0 1280x900x24 &
export DISPLAY=:99
sleep 1

echo "[1/3] 启动适配层 :5002 ..."
cd /app
python bank_vlm_adapter.py &
ADAPTER_PID=$!
sleep 2

echo "[2/3] 启动后端 Flask :5001 ..."
cd /app/backend
python web_app.py &
BACKEND_PID=$!
sleep 3

echo "[3/3] 启动前端静态服务 :5173 ..."
cd /app/frontend
serve -s dist -l 5173 &
FRONTEND_PID=$!

echo ""
echo "================================================================"
echo "  Midscene 云内一体化容器 已启动"
echo "  - 适配层(内部):   http://127.0.0.1:5002"
echo "  - 后端 API:       http://127.0.0.1:5001"
echo "  - 前端 UI:        http://127.0.0.1:5173/midscene"
echo "  访问:浏览器开 http://<服务器IP>:5173/midscene"
echo "================================================================"

# 任一进程退出则容器整体退出
wait -n
exit $?
