#!/bin/bash

# 本地上传脚本 - 将项目文件上传到腾讯云服务器

echo "=========================================="
echo "📤 上传项目到腾讯云服务器"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查参数
if [ $# -lt 2 ]; then
    echo "使用方法:"
    echo "  bash upload-to-server.sh <服务器IP> [用户名]"
    echo ""
    echo "示例:"
    echo "  bash upload-to-server.sh 123.45.67.89 root"
    echo "  bash upload-to-server.sh 123.45.67.89"
    echo ""
    exit 1
fi

SERVER_IP=$1
SERVER_USER=${2:-root}

echo "服务器信息:"
echo "  IP地址: $SERVER_IP"
echo "  用户名: $SERVER_USER"
echo "  项目目录: /Users/Zhuanz/2026_project/202603_demo_AppUi"
echo ""

# 检查服务器连接
echo -e "${GREEN}[1/3]${NC} 检查服务器连接..."
if ssh -o ConnectTimeout=5 $SERVER_USER@$SERVER_IP "echo '连接成功'" > /dev/null 2>&1; then
    echo "✓ 服务器连接成功"
else
    echo -e "${RED}✗ 无法连接到服务器${NC}"
    echo "请检查:"
    echo "  1. 服务器IP地址是否正确"
    echo "  2. 是否可以通过SSH连接"
    echo "  3. 服务器安全组是否开放SSH端口(22)"
    exit 1
fi

# 创建服务器目录
echo -e "${GREEN}[2/3]${NC} 在服务器上创建目录..."
ssh $SERVER_USER@$SERVER_IP "mkdir -p /var/www/app-ui"
echo "✓ 目录创建成功"

# 上传文件
echo -e "${GREEN}[3/3]${NC} 上传项目文件..."
echo "这可能需要几分钟,请耐心等待..."
echo ""

# 使用rsync上传,更快更可靠
rsync -avz --progress \
  --exclude='.git' \
  --exclude='node_modules' \
  --exclude='*.log' \
  --exclude='.DS_Store' \
  /Users/Zhuanz/2026_project/202603_demo_AppUi/ \
  $SERVER_USER@$SERVER_IP:/var/www/app-ui/

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo -e "${GREEN}✓ 文件上传完成!${NC}"
    echo "=========================================="
    echo ""
    echo "下一步:"
    echo "  1. SSH连接到服务器:"
    echo "     ssh $SERVER_USER@$SERVER_IP"
    echo ""
    echo "  2. 上传部署脚本到服务器:"
    echo "     scp server-deploy.sh $SERVER_USER@$SERVER_IP:/root/"
    echo ""
    echo "  3. 运行部署脚本:"
    echo "     bash /root/server-deploy.sh"
    echo ""
    echo "=========================================="
else
    echo ""
    echo -e "${RED}✗ 文件上传失败${NC}"
    exit 1
fi
