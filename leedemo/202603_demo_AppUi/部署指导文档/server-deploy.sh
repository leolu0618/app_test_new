#!/bin/bash

# 腾讯云服务器一键部署脚本
# 在服务器上运行此脚本即可完成部署

set -e  # 遇到错误立即退出

echo "=========================================="
echo "🚀 腾讯云服务器一键部署脚本"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then
    echo -e "${YELLOW}请使用root用户运行此脚本${NC}"
    echo "使用: sudo bash server-deploy.sh"
    exit 1
fi

# 创建应用目录
echo -e "${GREEN}[1/10]${NC} 创建应用目录..."
mkdir -p /var/www/app-ui
cd /var/www/app-ui
echo "✓ 目录创建成功: /var/www/app-ui"

# 检查Node.js是否已安装
echo -e "${GREEN}[2/10]${NC} 检查Node.js..."
if ! command -v node &> /dev/null; then
    echo "Node.js未安装,开始安装..."
    curl -fsSL https://deb.nodesource.com/setup_lts.x | bash -
    apt-get install -y nodejs
    echo "✓ Node.js安装成功: $(node -v)"
else
    echo "✓ Node.js已安装: $(node -v)"
fi

# 安装PM2
echo -e "${GREEN}[3/10]${NC} 检查PM2..."
if ! command -v pm2 &> /dev/null; then
    echo "PM2未安装,开始安装..."
    npm install -g pm2
    echo "✓ PM2安装成功: $(pm2 -v)"
else
    echo "✓ PM2已安装: $(pm2 -v)"
fi

# 检查项目文件
echo -e "${GREEN}[4/10]${NC} 检查项目文件..."
if [ ! -f "server.js" ]; then
    echo -e "${RED}错误: 未找到server.js文件${NC}"
    echo "请先上传项目文件到 /var/www/app-ui 目录"
    echo "可以使用以下命令在本地执行:"
    echo "  scp -r /Users/Zhuanz/2026_project/202603_demo_AppUi/* root@你的服务器IP:/var/www/app-ui/"
    exit 1
fi
echo "✓ 项目文件检查通过"

# 启动应用
echo -e "${GREEN}[5/10]${NC} 启动Node.js应用..."
pm2 delete app-ui 2>/dev/null || true
pm2 start server.js --name app-ui
pm2 save
echo "✓ 应用启动成功"

# 安装Nginx
echo -e "${GREEN}[6/10]${NC} 检查Nginx..."
if ! command -v nginx &> /dev/null; then
    echo "Nginx未安装,开始安装..."
    apt-get update
    apt-get install -y nginx
    echo "✓ Nginx安装成功"
else
    echo "✓ Nginx已安装"
fi

# 创建Nginx配置
echo -e "${GREEN}[7/10]${NC} 配置Nginx反向代理..."
cat > /etc/nginx/sites-available/app-ui << 'EOF'
server {
    listen 80;
    server_name _;

    # 日志配置
    access_log /var/log/nginx/app-ui-access.log;
    error_log /var/log/nginx/app-ui-error.log;

    # 主应用反向代理
    location / {
        proxy_pass http://127.0.0.1:1000;
        proxy_http_version 1.1;

        # 代理请求头
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 超时设置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;

        # 支持WebSocket
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_cache_bypass $http_upgrade;
    }

    # 静态资源缓存
    location ~* \.(jpg|jpeg|png|gif|ico|css|js|svg|woff|woff2|ttf|eot)$ {
        proxy_pass http://127.0.0.1:1000;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
EOF

# 启用配置
ln -sf /etc/nginx/sites-available/app-ui /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# 测试Nginx配置
nginx -t
if [ $? -eq 0 ]; then
    echo "✓ Nginx配置测试通过"
else
    echo -e "${RED}Nginx配置测试失败${NC}"
    exit 1
fi

# 重启Nginx
systemctl restart nginx
echo "✓ Nginx配置完成"

# 配置防火墙
echo -e "${GREEN}[8/10]${NC} 配置防火墙..."
if command -v ufw &> /dev/null; then
    ufw --force enable
    ufw allow 22/tcp
    ufw allow 80/tcp
    ufw allow 443/tcp
    echo "✓ 防火墙配置完成"
else
    echo "⚠ UFW未安装,跳过防火墙配置"
fi

# 设置PM2开机自启
echo -e "${GREEN}[9/10]${NC} 配置开机自启..."
pm2 startup systemd -u root --hp /root
pm2 save
echo "✓ 开机自启配置完成"

# 显示部署结果
echo ""
echo "=========================================="
echo -e "${GREEN}🎉 部署完成!${NC}"
echo "=========================================="
echo ""
echo "📊 服务状态:"
echo "  ✓ Node.js应用运行中"
echo "  ✓ Nginx反向代理运行中"
echo ""
echo "🌐 访问地址:"
echo "  http://$(curl -s ifconfig.me)"
echo ""
echo "📝 常用命令:"
echo "  pm2 status                    # 查看应用状态"
echo "  pm2 logs app-ui               # 查看应用日志"
echo "  pm2 restart app-ui            # 重启应用"
echo "  systemctl status nginx       # 查看Nginx状态"
echo "  tail -f /var/log/nginx/app-ui-error.log  # 查看Nginx日志"
echo ""
echo "⚠️  重要提示:"
echo "  1. 请在腾讯云控制台配置安全组,开放80端口"
echo "  2. 如需HTTPS,请配置SSL证书"
echo "  3. 如需域名访问,请配置DNS解析"
echo ""
echo "=========================================="

# 显示端口监听
echo ""
echo "🔍 端口监听状态:"
netstat -tlnp | grep -E ':80|:1000'
