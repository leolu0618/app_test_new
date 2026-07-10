# 内网穿透方案 - 临时测试使用

## 🔗 方案三:内网穿透

### 1. 使用frp (推荐)

#### 架构
```
内网服务器(NAT后) <---> frp客户端 <---> frp服务器(有公网IP) <---> 用户访问
```

#### 步骤1: 购买/准备frp服务器
推荐使用:
- 阿里云轻量应用服务器 (1核1G即可)
- 腾讯云轻量应用服务器
- 或使用免费frp服务器 (不稳定)

#### 步骤2: 配置frp服务器

在服务器上编辑 `frps.ini`:
```ini
[common]
# frp监听端口
bind_port = 7000

# HTTP代理端口 (可选)
vhost_http_port = 8080

# HTTPS代理端口 (可选)
vhost_https_port = 8443

# Dashboard管理端口
dashboard_port = 7500
dashboard_user = admin
dashboard_pwd = your_password

# 认证token
token = your_secret_token

# 日志
log_file = ./frps.log
log_level = info
log_max_days = 3
```

启动frp服务器:
```bash
# 下载frp
wget https://github.com/fatedier/frp/releases/download/v0.52.0/frp_0.52.0_linux_amd64.tar.gz
tar -zxvf frp_0.52.0_linux_amd64.tar.gz
cd frp_0.52.0_linux_amd64

# 启动服务器
./frps -c frps.ini

# 后台运行
nohup ./frps -c frps.ini > /dev/null 2>&1 &

# 或使用systemd管理
sudo nano /etc/systemd/system/frps.service
```

systemd配置:
```ini
[Unit]
Description=frp server
After=network.target

[Service]
Type=simple
User=root
Restart=on-failure
RestartSec=5s
ExecStart=/root/frp/frps -c /root/frp/frps.ini

[Install]
WantedBy=multi-user.target
```

启动服务:
```bash
sudo systemctl start frps
sudo systemctl enable frps
sudo systemctl status frps
```

#### 步骤3: 配置frp客户端

在本地电脑编辑 `frpc.ini`:
```ini
[common]
# frp服务器地址
server_addr = your-frp-server-ip
server_port = 7000

# 认证token (必须与服务器一致)
token = your_secret_token

# 你的本地服务配置
[app-ui]
type = tcp
local_ip = 127.0.0.1
local_port = 1000
remote_port = 6000  # 访问时使用的端口

# 或者使用HTTP代理
[app-ui-http]
type = http
local_ip = 127.0.0.1
local_port = 1000
custom_domains = your-domain.com  # 需要配置域名解析
```

启动客户端:
```bash
# 下载frp客户端
# 访问 https://github.com/fatedier/frp/releases
# 下载对应系统的版本

# Mac
wget https://github.com/fatedier/frp/releases/download/v0.52.0/frp_0.52.0_darwin_amd64.tar.gz

# Windows
# 下载 frp_0.52.0_windows_amd64.zip

# 启动客户端
./frpc -c frpc.ini

# 后台运行 (Mac/Linux)
nohup ./frpc -c frpc.ini > /dev/null 2>&1 &
```

#### 步骤4: 访问服务

TCP模式:
```
http://your-frp-server-ip:6000
```

HTTP模式 (需要配置域名):
```
http://your-domain.com
```

---

### 2. 使用ngrok (最简单)

#### 优点
- 无需购买服务器
- 即开即用
- 自动HTTPS

#### 缺点
- 免费版有限制
- 域名不固定

#### 使用步骤

**方法1: 使用官方ngrok**
```bash
# 注册账号
# 访问 https://ngrok.com/signup

# 下载ngrok
# Mac
brew install ngrok

# Windows
# 从官网下载安装包

# 认证
ngrok authtoken your_auth_token

# 启动隧道
ngrok http 1000

# 访问显示的URL
# 例如: https://random-id.ngrok-free.app
```

**高级配置**
```bash
# 指定子域名 (付费版)
ngrok http 1000 --domain=your-subdomain.ngrok.io

# 绑定自定义域名 (需要证书)
ngrok http 1000 --domain=your-domain.com
```

**方法2: 使用ngrok配置文件**

创建 `ngrok.yml`:
```yaml
version: "2"
authtoken: your_auth_token

tunnels:
  app-ui:
    addr: 1000
    proto: http
    bind_tls: true
    hostname: your-subdomain.ngrok.io  # 付费版

  app-ui-custom:
    addr: 1000
    proto: http
    bind_tls: true
    host_header: your-domain.com
    crt: /path/to/cert.pem
    key: /path/to/key.pem
```

启动:
```bash
ngrok start -config ngrok.yml app-ui
```

---

### 3. 使用localtunnel

#### 安装
```bash
npm install -g localtunnel
```

#### 使用
```bash
# 基本使用
lt --port 1000

# 指定子域名
lt --port 1000 --subdomain your-subdomain

# 本地调试 (禁止外部访问)
lt --port 1000 --local-host localhost
```

#### 访问
```
https://your-subname.loca.lt
```

---

### 4. 使用Cloudflare Tunnel

#### 优点
- 完全免费
- 固定域名
- 自动HTTPS
- 速度快

#### 步骤1: 注册Cloudflare

1. 注册Cloudflare账号
2. 添加你的域名到Cloudflare
3. 将DNS服务器改为Cloudflare的DNS

#### 步骤2: 安装cloudflared

```bash
# Mac
brew install cloudflare/cloudflare/cloudflared

# Linux
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb

# Windows
# 从GitHub下载exe文件
```

#### 步骤3: 创建隧道

```bash
# 登录
cloudflared tunnel login

# 创建隧道
cloudflared tunnel create app-ui

# 会显示:
# tunnel ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx

# 配置隧道
cloudflared tunnel route dns app-ui your-domain.com

# 创建配置文件
nano ~/.cloudflared/config.yml
```

配置文件内容:
```yaml
tunnel: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
credentials-file: /home/your-user/.cloudflared/xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx.json

ingress:
  - hostname: your-domain.com
    service: http://localhost:1000
  - service: http_status:404
```

#### 步骤4: 启动隧道

```bash
# 前台运行
cloudflared tunnel run app-ui

# 后台运行 (Linux)
sudo cloudflared service install
sudo systemctl start cloudflared
sudo systemctl enable cloudflared

# Mac (使用launchd)
sudo cloudflared service install
launchctl start com.cloudflare.cloudflared
```

#### 步骤5: 访问

```
https://your-domain.com
```

---

## 📊 内网穿透方案对比

| 方案 | 免费额度 | 域名 | HTTPS | 稳定性 | 配置难度 |
|------|---------|------|-------|--------|---------|
| frp | 依赖服务器 | 自定义 | 需配置 | 高 | 中等 |
| ngrok | 有限 | 随机 | ✓ | 高 | 简单 |
| localtunnel | 有限 | 随机 | ✓ | 中 | 最简单 |
| Cloudflare Tunnel | 完全免费 | 自定义 | ✓ | 高 | 中等 |

## 💡 选择建议

- **临时测试**: 使用ngrok或localtunnel
- **长期使用**: 搭建frp服务器或使用Cloudflare Tunnel
- **需要固定域名**: frp或Cloudflare Tunnel
- **最简单快速**: ngrok

## ⚠️ 注意事项

1. **安全性**: 内网穿透会暴露本地服务到公网,需要注意安全
2. **性能**: 内网穿透会增加延迟
3. **稳定性**: 免费服务可能有流量限制或稳定性问题
4. **合规性**: 确保使用符合当地法律法规
