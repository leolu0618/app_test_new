# 云服务器部署指南

## 🚀 完整部署步骤

### 1. 购买云服务器

#### 腾讯云轻量应用服务器 (推荐)
```bash
# 配置建议
- CPU: 2核
- 内存: 2GB
- 存储: 50GB SSD
- 带宽: 4Mbps
- 操作系统: Ubuntu 22.04 LTS
- 价格: 约 ¥50/月
```

#### 购买后获得信息
- 公网IP地址
- 登录密码/密钥
- 安全组配置

---

### 2. 配置服务器安全组

#### 腾讯云安全组配置
```
入站规则:
1. SSH (22)    → 来源: 你的IP / 0.0.0.0/0
2. HTTP (80)   → 来源: 0.0.0.0/0
3. HTTPS (443) → 来源: 0.0.0.0/0
4. 自定义端口 1000 → 来源: 0.0.0.0/0 (临时使用,配置反向代理后可删除)

出站规则:
- 全部允许
```

#### 阿里云安全组配置
```json
{
  "InboundRules": [
    {
      "PortRange": "22/22",
      "Protocol": "TCP",
      "SourceCidrIp": "0.0.0.0/0"
    },
    {
      "PortRange": "80/80",
      "Protocol": "TCP",
      "SourceCidrIp": "0.0.0.0/0"
    },
    {
      "PortRange": "443/443",
      "Protocol": "TCP",
      "SourceCidrIp": "0.0.0.0/0"
    }
  ]
}
```

---

### 3. 连接服务器

#### 使用SSH连接
```bash
# 替换以下信息
# IP: 你的服务器公网IP
# USER: root 或 ubuntu
ssh root@你的服务器IP

# 首次登录会提示输入密码
```

#### 使用SSH密钥连接 (更安全)
```bash
# 在本地生成密钥对
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"

# 将公钥复制到服务器
ssh-copy-id -i ~/.ssh/id_rsa.pub root@你的服务器IP

# 之后可以使用密钥登录
ssh -i ~/.ssh/id_rsa root@你的服务器IP
```

---

### 4. 安装Node.js环境

#### 方法1: 使用nvm安装 (推荐)
```bash
# 安装nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash

# 重新加载配置
source ~/.bashrc

# 安装最新LTS版本Node.js
nvm install --lts
nvm use --lts
nvm alias default lts/*

# 验证安装
node -v
npm -v
```

#### 方法2: 使用官方源安装
```bash
# 下载Node.js
wget https://nodejs.org/dist/v18.19.0/node-v18.19.0-linux-x64.tar.xz

# 解压
tar -xf node-v18.19.0-linux-x64.tar.xz

# 移动到系统目录
sudo mv node-v18.19.0-linux-x64 /usr/local/node

# 配置环境变量
echo 'export PATH=/usr/local/node/bin:$PATH' >> ~/.bashrc
source ~/.bashrc

# 验证安装
node -v
npm -v
```

---

### 5. 部署应用

#### 方案A: 直接部署 (简单快速)
```bash
# 创建项目目录
mkdir -p /var/www/app-ui
cd /var/www/app-ui

# 安装PM2 (进程管理器)
npm install -g pm2

# 上传项目文件到服务器
# 方法1: 使用scp命令
scp -r /Users/Zhuanz/2026_project/202603_demo_AppUi/* root@你的服务器IP:/var/www/app-ui/

# 方法2: 使用Git (推荐)
# 在服务器上:
git clone 你的代码仓库URL /var/www/app-ui

# 安装依赖 (如果有package.json)
npm install

# 启动应用 (使用PM2)
pm2 start server.js --name app-ui

# 设置开机自启
pm2 startup
pm2 save

# 查看日志
pm2 logs app-ui
pm2 monit
```

#### 方案B: 使用Docker部署 (推荐)
```bash
# 安装Docker
curl -fsSL https://get.docker.com | sh

# 启动Docker服务
sudo systemctl start docker
sudo systemctl enable docker

# 构建镜像
cd /var/www/app-ui
docker build -t app-ui:latest .

# 运行容器
docker run -d \
  --name app-ui \
  -p 1000:1000 \
  --restart=unless-stopped \
  app-ui:latest

# 查看运行状态
docker ps
docker logs app-ui

# 管理容器
docker stop app-ui
docker start app-ui
docker restart app-ui
```

---

### 6. 配置Nginx反向代理 (重要!)

#### 安装Nginx
```bash
# 更新软件源
sudo apt update

# 安装Nginx
sudo apt install nginx -y

# 启动Nginx
sudo systemctl start nginx
sudo systemctl enable nginx
```

#### 配置反向代理
```bash
# 创建配置文件
sudo nano /etc/nginx/sites-available/app-ui

# 添加以下配置
```

#### Nginx配置文件内容
```nginx
server {
    listen 80;
    server_name your-domain.com;  # 替换为你的域名

    # 日志配置
    access_log /var/log/nginx/app-ui-access.log;
    error_log /var/log/nginx/app-ui-error.log;

    # 反向代理到Node.js应用
    location / {
        proxy_pass http://127.0.0.1:1000;
        proxy_http_version 1.1;

        # WebSocket支持 (如果需要)
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_cache_bypass $http_upgrade;

        # 请求头设置
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 超时设置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;

        # 缓存设置 (静态资源)
        proxy_cache_bypass $http_upgrade;

        # Gzip压缩
        gzip on;
        gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;
    }

    # 静态文件缓存
    location ~* \.(jpg|jpeg|png|gif|ico|css|js|svg|woff|woff2|ttf|eot)$ {
        proxy_pass http://127.0.0.1:1000;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}

# HTTPS重定向 (配置SSL后取消注释)
# server {
#     listen 80;
#     server_name your-domain.com;
#     return 301 https://$server_name$request_uri;
# }
```

#### 启用配置
```bash
# 创建符号链接
sudo ln -s /etc/nginx/sites-available/app-ui /etc/nginx/sites-enabled/

# 删除默认配置 (可选)
sudo rm /etc/nginx/sites-enabled/default

# 测试配置
sudo nginx -t

# 重新加载Nginx
sudo systemctl reload nginx

# 检查状态
sudo systemctl status nginx
```

---

### 7. 配置防火墙

#### 使用UFW (Ubuntu防火墙)
```bash
# 启用UFW
sudo ufw enable

# 允许SSH
sudo ufw allow 22/tcp

# 允许HTTP
sudo ufw allow 80/tcp

# 允许HTTPS
sudo ufw allow 443/tcp

# 查看状态
sudo ufw status

# 如果需要,允许应用端口 (不推荐,使用Nginx反向代理即可)
# sudo ufw allow 1000/tcp
```

#### 使用iptables
```bash
# 查看当前规则
sudo iptables -L -n

# 允许SSH
sudo iptables -A INPUT -p tcp --dport 22 -j ACCEPT

# 允许HTTP
sudo iptables -A INPUT -p tcp --dport 80 -j ACCEPT

# 允许HTTPS
sudo iptables -A INPUT -p tcp --dport 443 -j ACCEPT

# 保存规则
sudo apt install iptables-persistent -y
sudo netfilter-persistent save
```

---

### 8. 配置域名解析

#### 购买域名
推荐平台:
- 阿里云万网
- 腾讯云DNSPod
- Cloudflare

#### 配置DNS解析记录
```
记录类型: A
主机记录: @ 或 www
记录值: 你的服务器公网IP
TTL: 600
```

#### 验证DNS解析
```bash
# 在本地执行
ping your-domain.com

# 或使用nslookup
nslookup your-domain.com

# 查看详细DNS信息
dig your-domain.com
```

---

### 9. 配置SSL证书 (HTTPS)

#### 方法1: 使用Let's Encrypt免费证书 (推荐)
```bash
# 安装Certbot
sudo apt install certbot python3-certbot-nginx -y

# 自动配置SSL
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# 按提示输入邮箱,同意条款

# 证书自动续期 (Certbot已配置cron任务)
sudo certbot renew --dry-run

# 查看证书信息
sudo certbot certificates
```

#### 方法2: 手动配置SSL证书
```bash
# 生成自签名证书 (测试用)
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/ssl/private/app-ui.key \
  -out /etc/ssl/certs/app-ui.crt

# 或使用商业证书
# 将证书文件上传到服务器:
# - 私钥: /etc/ssl/private/app-ui.key
# - 证书: /etc/ssl/certs/app-ui.crt
# - 中间证书: /etc/ssl/certs/app-ui-chain.crt
```

#### Nginx SSL配置
```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    # SSL证书配置
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    # SSL优化配置
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    # HSTS (可选)
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # 其他配置...
    location / {
        proxy_pass http://127.0.0.1:1000;
        # ... 其他proxy配置
    }
}
```

---

### 10. 性能优化

#### Nginx优化
```nginx
# 在/etc/nginx/nginx.conf中添加
worker_processes auto;
worker_connections 1024;

http {
    # Gzip压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript
               application/json application/javascript application/xml+rss
               application/rss+xml font/truetype font/opentype
               application/vnd.ms-fontobject image/svg+xml;

    # 缓存配置
    proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=my_cache:10m max_size=1g inactive=60m;

    # 静态文件缓存
    open_file_cache max=1000 inactive=20s;
    open_file_cache_valid 30s;
    open_file_cache_min_uses 2;
}
```

#### Node.js优化
```javascript
// 在server.js中添加
const cluster = require('cluster');
const numCPUs = require('os').cpus().length;

if (cluster.isMaster) {
    // Fork workers
    for (let i = 0; i < numCPUs; i++) {
        cluster.fork();
    }
    cluster.on('exit', (worker, code, signal) => {
        console.log(`Worker ${worker.process.pid} died`);
        cluster.fork();
    });
} else {
    // Worker process
    // 原有的服务器代码...
}
```

---

### 11. 监控和日志

#### PM2监控
```bash
# 实时监控
pm2 monit

# 查看日志
pm2 logs app-ui

# 查看详细信息
pm2 show app-ui

# 导出日志
pm2 logs app-ui --nostream > app-ui.log
```

#### 系统监控
```bash
# 安装htop
sudo apt install htop -y

# 查看系统资源
htop

# 查看磁盘使用
df -h

# 查看内存使用
free -h

# 查看端口占用
sudo netstat -tlnp
```

#### Nginx日志
```bash
# 访问日志
sudo tail -f /var/log/nginx/app-ui-access.log

# 错误日志
sudo tail -f /var/log/nginx/app-ui-error.log

# 分析访问日志
sudo awk '{print $1}' /var/log/nginx/app-ui-access.log | sort | uniq -c | sort -nr
```

---

### 12. 安全加固

#### 系统安全
```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装fail2ban (防止暴力破解)
sudo apt install fail2ban -y

# 配置fail2ban
sudo cp /etc/fail2ban/jail.conf /etc/fail2ban/jail.local
sudo systemctl start fail2ban
sudo systemctl enable fail2ban

# 配置自动安全更新
sudo apt install unattended-upgrades -y
sudo dpkg-reconfigure -plow unattended-upgrades
```

#### SSH安全
```bash
# 编辑SSH配置
sudo nano /etc/ssh/sshd_config

# 修改以下配置
Port 2222                    # 修改默认端口
PermitRootLogin no          # 禁止root登录
PasswordAuthentication no    # 禁用密码登录 (使用密钥)
PubkeyAuthentication yes    # 启用密钥认证

# 重启SSH
sudo systemctl restart sshd
```

#### 应用安全
```bash
# 限制PM2访问
pm2 set app-ui env:NODE_ENV=production

# 配置防火墙只允许特定IP (可选)
sudo ufw allow from 你的IP to any port 2222
```

---

### 13. 备份策略

#### 自动备份脚本
```bash
# 创建备份脚本
sudo nano /usr/local/bin/backup-app-ui.sh

#!/bin/bash
BACKUP_DIR="/var/backups/app-ui"
DATE=$(date +%Y%m%d_%H%M%S)
APP_DIR="/var/www/app-ui"

# 创建备份目录
mkdir -p $BACKUP_DIR

# 备份应用文件
tar -czf $BACKUP_DIR/app-ui-$DATE.tar.gz $APP_DIR

# 备份数据库 (如果有)
# mysqldump -u username -p database_name > $BACKUP_DIR/database-$DATE.sql

# 删除30天前的备份
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: app-ui-$DATE.tar.gz"

# 添加执行权限
sudo chmod +x /usr/local/bin/backup-app-ui.sh

# 配置定时任务 (每天凌晨2点备份)
crontab -e

# 添加以下行
0 2 * * * /usr/local/bin/backup-app-ui.sh
```

---

### 14. 故障排查

#### 常见问题

**1. 无法访问网站**
```bash
# 检查Nginx状态
sudo systemctl status nginx

# 检查PM2状态
pm2 status

# 检查端口监听
sudo netstat -tlnp | grep :80

# 查看Nginx错误日志
sudo tail -f /var/log/nginx/error.log
```

**2. 502 Bad Gateway**
```bash
# 检查Node.js应用是否运行
pm2 status

# 重启应用
pm2 restart app-ui

# 检查端口是否被占用
sudo lsof -i :1000
```

**3. SSL证书问题**
```bash
# 检查证书有效期
sudo certbot certificates

# 手动续期证书
sudo certbot renew

# 查看Nginx SSL错误
sudo tail -f /var/log/nginx/app-ui-error.log
```

---

## 🎯 部署检查清单

- [ ] 购买云服务器
- [ ] 配置安全组规则
- [ ] SSH连接服务器
- [ ] 安装Node.js环境
- [ ] 部署应用文件
- [ ] 使用PM2启动应用
- [ ] 配置Nginx反向代理
- [ ] 配置防火墙规则
- [ ] 购买并配置域名
- [ ] 配置DNS解析
- [ ] 安装SSL证书
- [ ] 配置HTTPS
- [ ] 性能优化
- [ ] 配置监控
- [ ] 安全加固
- [ ] 配置自动备份
- [ ] 测试访问

---

## 📞 技术支持

如遇到问题,可以:
1. 查看日志文件排查问题
2. 参考官方文档
3. 搜索错误信息
4. 联系云服务商技术支持
