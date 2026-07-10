#!/bin/bash
# 腾讯云服务器一键部署脚本
# 在服务器上运行此脚本

set -e

echo "=========================================="
echo "🚀 开始部署应用到腾讯云服务器"
echo "=========================================="
echo ""

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then 
    echo -e "${YELLOW}请使用root用户运行: sudo bash server-setup.sh${NC}"
    exit 1
fi

# 1. 更新系统
echo -e "${GREEN}[1/8]${NC} 更新系统..."
apt update && apt upgrade -y

# 2. 安装Node.js
echo -e "${GREEN}[2/8]${NC} 安装Node.js..."
if ! command -v node &> /dev/null; then
    curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
    apt install -y nodejs
    echo "✓ Node.js $(node -v) 安装成功"
else
    echo "✓ Node.js $(node -v) 已安装"
fi

# 3. 安装PM2
echo -e "${GREEN}[3/8]${NC} 安装PM2..."
if ! command -v pm2 &> /dev/null; then
    npm install -g pm2
    echo "✓ PM2 $(pm2 -v) 安装成功"
else
    echo "✓ PM2 $(pm2 -v) 已安装"
fi

# 4. 检查项目文件
echo -e "${GREEN}[4/8]${NC} 检查项目文件..."
APP_DIR="/var/www/app-ui"
if [ ! -d "$APP_DIR" ]; then
    mkdir -p $APP_DIR
    echo "⚠️  请先上传项目文件到 $APP_DIR"
    echo "   本地执行: scp -r /Users/Zhuanz/2026_project/202603_demo_AppUi/* root@服务器IP:/var/www/app-ui/"
    exit 1
fi
echo "✓ 项目目录已就绪"

# 5. 安装Nginx
echo -e "${GREEN}[5/8]${NC} 安装Nginx..."
if ! command -v nginx &> /dev/null; then
    apt install -y nginx
    echo "✓ Nginx 安装成功"
else
    echo "✓ Nginx 已安装"
fi

# 6. 配置Nginx
echo -e "${GREEN}[6/8]${NC} 配置Nginx反向代理..."
cat > /etc/nginx/sites-available/app-ui << 'EOF'
server {
    listen 80;
    server_name _;
    
    # 日志
    access_log /var/log/nginx/app-ui-access.log;
    error_log /var/log/nginx/app-ui-error.log;
    
    # 反向代理
    location / {
        proxy_pass http://127.0.0.1:1000;
        proxy_http_version 1.1;
        
        # 请求头
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 超时
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # 静态资源缓存
    location ~* \.(jpg|jpeg|png|gif|ico|css|js|svg)$ {
        proxy_pass http://127.0.0.1:1000;
        expires 30d;
        add_header Cache-Control "public";
    }
}
EOF

# 启用配置
ln -sf /etc/nginx/sites-available/app-ui /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# 测试配置
nginx -t
systemctl restart nginx
echo "✓ Nginx 配置完成"

# 7. 启动应用
echo -e "${GREEN}[7/8]${NC} 启动Node.js应用..."
cd $APP_DIR

# 停止旧进程
pm2 delete app-ui 2>/dev/null || true

# 启动新应用
pm2 start server.js --name app-ui
pm2 save

# 设置开机自启
pm2 startup systemd -u root --hp /root
echo "✓ 应用启动成功"

# 8. 配置防火墙
echo -e "${GREEN}[8/8]${NC} 配置防火墙..."
ufw --force enable 2>/dev/null || true
ufw allow 22/tcp 2>/dev/null || true
ufw allow 80/tcp 2>/dev/null || true
ufw allow 443/tcp 2>/dev/null || true
echo "✓ 防火墙配置完成"

# 完成
echo ""
echo "=========================================="
echo -e "${GREEN}🎉 部署完成!${NC}"
echo "=========================================="
echo ""
echo "📊 服务状态:"
pm2 status
echo ""
echo "🌐 访问地址:"
SERVER_IP=$(curl -s ifconfig.me)
echo "   http://$SERVER_IP"
echo ""
echo "📝 常用命令:"
echo "   pm2 status                    # 查看应用"
echo "   pm2 logs app-ui               # 查看日志"
echo "   pm2 restart app-ui            # 重启应用"
echo "   systemctl status nginx         # 查看Nginx"
echo ""
echo "🔍 检查端口:"
netstat -tlnp | grep -E ':80|:1000'
echo ""
