#!/bin/bash

# 腾讯云自动部署脚本 - 交互式版本
# 本地执行,自动完成所有部署步骤

echo "╔══════════════════════════════════════════════════════════╗"
echo "║         🚀 腾讯云服务器自动部署工具                      ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 步骤计数器
STEP=1
TOTAL_STEPS=6

# 函数: 显示步骤
show_step() {
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo -e "${BLUE}[${STEP}/${TOTAL_STEPS}]${NC} $1"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    ((STEP++))
}

# 函数: 成功消息
success() {
    echo -e "${GREEN}✓${NC} $1"
}

# 函数: 警告消息
warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# 函数: 错误消息
error() {
    echo -e "${RED}✗${NC} $1"
}

# 检查必要的命令
check_command() {
    if ! command -v $1 &> /dev/null; then
        error "未找到命令: $1"
        return 1
    fi
    return 0
}

# 检查必要工具
echo "检查必要工具..."
MISSING_TOOLS=0

if ! check_command ssh; then ((MISSING_TOOLS++)); fi
if ! check_command rsync; then ((MISSING_TOOLS++)); fi

if [ $MISSING_TOOLS -gt 0 ]; then
    error "缺少 $MISSING_TOOLS 个必要工具"
    echo "请先安装必要工具:"
    echo "  macOS: brew install openssh rsync"
    exit 1
fi

success "所有必要工具已就绪"

# 获取服务器信息
show_step "输入服务器信息"

read -p "请输入服务器公网IP: " SERVER_IP

if [ -z "$SERVER_IP" ]; then
    error "服务器IP不能为空"
    exit 1
fi

read -p "请输入SSH用户名 [默认: root]: " SERVER_USER
SERVER_USER=${SERVER_USER:-root}

echo ""
echo "服务器配置:"
echo "  IP地址: $SERVER_IP"
echo "  用户名: $SERVER_USER"
echo ""
read -p "确认信息正确? [Y/n]: " CONFIRM
if [[ "$CONFIRM" =~ ^[Nn]$ ]]; then
    echo "已取消部署"
    exit 0
fi

# 测试服务器连接
show_step "测试服务器连接"

echo "正在连接 $SERVER_USER@$SERVER_IP ..."
if ssh -o ConnectTimeout=10 -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP "echo '连接成功'" > /dev/null 2>&1; then
    success "服务器连接成功"
else
    error "无法连接到服务器"
    echo ""
    echo "请检查:"
    echo "  1. 服务器IP地址是否正确"
    echo "  2. SSH服务是否运行"
    echo "  3. 腾讯云安全组是否开放22端口"
    echo "  4. 是否可以通过SSH连接"
    exit 1
fi

# 上传项目文件
show_step "上传项目文件到服务器"

PROJECT_DIR="/Users/Zhuanz/2026_project/202603_demo_AppUi"

echo "项目目录: $PROJECT_DIR"
echo "目标目录: /var/www/app-ui"
echo ""
echo "开始上传文件,这可能需要几分钟..."

# 在服务器上创建目录
ssh $SERVER_USER@$SERVER_IP "mkdir -p /var/www/app-ui"

# 使用rsync上传
if rsync -avz --progress \
  --exclude='.git' \
  --exclude='node_modules' \
  --exclude='*.log' \
  --exclude='.DS_Store' \
  --exclude='deploy-package' \
  "$PROJECT_DIR/" \
  "$SERVER_USER@$SERVER_IP:/var/www/app-ui/"; then

    success "文件上传完成"
else
    error "文件上传失败"
    exit 1
fi

# 上传部署脚本
show_step "上传部署脚本"

if scp "$PROJECT_DIR/server-deploy.sh" $SERVER_USER@$SERVER_IP:/tmp/server-deploy.sh 2>/dev/null; then
    success "部署脚本上传完成"
else
    warning "部署脚本上传失败,将使用内联命令"
    USE_INLINE_SCRIPT=1
fi

# 远程执行部署
show_step "在服务器上部署应用"

echo "正在服务器上安装和配置..."
echo ""

if [ "$USE_INLINE_SCRIPT" = "1" ]; then
    # 使用内联命令部署
    ssh $SERVER_USER@$SERVER_IP bash << 'ENDSSH'
        set -e

        echo "安装Node.js..."
        if ! command -v node &> /dev/null; then
            curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
            apt-get install -y nodejs
        fi

        echo "安装PM2..."
        npm install -g pm2

        echo "安装Nginx..."
        apt-get update
        apt-get install -y nginx

        echo "配置Nginx..."
        cat > /etc/nginx/sites-available/app-ui << 'NGINXCONF'
server {
    listen 80;
    server_name _;
    location / {
        proxy_pass http://127.0.0.1:1000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
NGINXCONF

        ln -sf /etc/nginx/sites-available/app-ui /etc/nginx/sites-enabled/
        rm -f /etc/nginx/sites-enabled/default

        nginx -t
        systemctl restart nginx

        echo "启动应用..."
        cd /var/www/app-ui
        pm2 delete app-ui 2>/dev/null || true
        pm2 start server.js --name app-ui
        pm2 save
        pm2 startup systemd -u root --hp /root

        echo "配置防火墙..."
        ufw --force enable 2>/dev/null || true
        ufw allow 22/tcp 2>/dev/null || true
        ufw allow 80/tcp 2>/dev/null || true

        echo "✓ 部署完成"
ENDSSH
else
    # 使用上传的脚本
    ssh $SERVER_USER@$SERVER_IP "bash /tmp/server-deploy.sh"
fi

if [ $? -eq 0 ]; then
    success "服务器部署完成"
else
    error "服务器部署失败"
    exit 1
fi

# 验证部署
show_step "验证部署"

echo "检查服务状态..."

# 检查PM2
PM2_STATUS=$(ssh $SERVER_USER@$SERVER_IP "pm2 status --raw" | grep app-ui | wc -l)
if [ $PM2_STATUS -gt 0 ]; then
    success "Node.js应用运行中"
else
    warning "Node.js应用可能未正常运行"
fi

# 检查Nginx
NGINX_STATUS=$(ssh $SERVER_USER@$SERVER_IP "systemctl is-active nginx")
if [ "$NGINX_STATUS" = "active" ]; then
    success "Nginx运行中"
else
    warning "Nginx可能未正常运行"
fi

# 检查端口
PORT_80=$(ssh $SERVER_USER@$SERVER_IP "netstat -tln 2>/dev/null | grep ':80 ' | wc -l")
if [ $PORT_80 -gt 0 ]; then
    success "端口80已监听"
else
    warning "端口80未监听"
fi

PORT_1000=$(ssh $SERVER_USER@$SERVER_IP "netstat -tln 2>/dev/null | grep ':1000 ' | wc -l")
if [ $PORT_1000 -gt 0 ]; then
    success "端口1000已监听"
else
    warning "端口1000未监听"
fi

# 显示结果
echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║                  🎉 部署完成!                            ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "🌐 访问地址:"
echo "   http://$SERVER_IP"
echo ""
echo "📝 常用命令:"
echo ""
echo "   SSH连接服务器:"
echo "   ssh $SERVER_USER@$SERVER_IP"
echo ""
echo "   查看应用状态:"
echo "   pm2 status"
echo ""
echo "   查看应用日志:"
echo "   pm2 logs app-ui"
echo ""
echo "   重启应用:"
echo "   pm2 restart app-ui"
echo ""
echo "   查看Nginx状态:"
echo "   systemctl status nginx"
echo ""
echo "   重启Nginx:"
echo "   systemctl restart nginx"
echo ""
echo "📊 服务监控:"
echo "   htop                    # 系统资源"
echo "   pm2 monit              # 应用监控"
echo ""
echo "🔧 故障排查:"
echo "   pm2 logs app-ui        # 查看应用日志"
echo "   tail -f /var/log/nginx/error.log  # 查看Nginx日志"
echo ""
echo "⚠️  重要提示:"
echo "   1. 确保腾讯云安全组已开放80端口"
echo "   2. 如需HTTPS,请配置SSL证书"
echo "   3. 建议定期备份数据"
echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║     现在可以访问 http://$SERVER_IP 了!              ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
