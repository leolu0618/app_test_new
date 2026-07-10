# 部署快速开始指南

## 🎯 快速选择部署方案

根据你的需求选择合适的方案:

### 场景1: 临时测试给朋友看 (几分钟内完成)
✅ **推荐**: 使用ngrok或localtunnel

```bash
# 方法1: 使用ngrok
# 1. 注册并下载: https://ngrok.com/signup
# 2. 安装后执行:
ngrok http 1000
# 3. 复制显示的URL给朋友即可

# 方法2: 使用localtunnel
npm install -g localtunnel
lt --port 1000
```

**访问URL示例**:
- ngrok: `https://random-id.ngrok-free.app`
- localtunnel: `https://random-name.loca.lt`

---

### 场景2: 长期稳定使用 (1小时内完成)
✅ **推荐**: 使用Vercel或Netlify

#### Vercel部署 (推荐)
```bash
# 1. 安装CLI
npm install -g vercel

# 2. 在项目目录执行
vercel

# 3. 按提示操作
# - 登录GitHub账号
# - 项目名称: app-ui
# - 是否修改配置: No

# 4. 生产部署
vercel --prod
```

**访问URL**: `https://app-ui.vercel.app`

#### Netlify部署
```bash
# 方法1: Git集成
# 1. 将代码推送到GitHub
# 2. 访问 https://app.netlify.com
# 3. 点击"New site from Git"
# 4. 选择GitHub仓库
# 5. 自动部署

# 方法2: CLI部署
npm install -g netlify-cli
netlify login
netlify deploy --prod
```

---

### 场景3: 企业级生产环境 (半天到1天)
✅ **推荐**: 购买云服务器+完整配置

详细步骤见 `CLOUD_DEPLOYMENT_GUIDE.md`

**主要步骤**:
1. 购买云服务器 (腾讯云/阿里云)
2. 配置安全组和防火墙
3. 安装Node.js和Nginx
4. 部署应用
5. 配置域名和SSL证书

---

### 场景4: 国内访问优化 (1小时内完成)
✅ **推荐**: 使用CloudBase或EdgeOne Pages

#### CloudBase部署
```bash
# 1. 安装CLI
npm install -g @cloudbase/cli

# 2. 登录
tcb login

# 3. 创建项目
tcb init

# 4. 部署
tcb hosting deploy
```

#### EdgeOne Pages部署
通过腾讯云控制台一键部署

---

## 📋 快速部署检查清单

### 方案1: 内网穿透 (ngrok/localtunnel)

- [ ] 注册并安装工具
- [ ] 启动本地服务 (`node server.js`)
- [ ] 运行穿透工具
- [ ] 测试访问公网URL
- [ ] 分享URL给朋友

**时间**: 5-10分钟

---

### 方案2: Vercel部署

- [ ] 注册Vercel账号
- [ ] 安装Vercel CLI
- [ ] 连接GitHub仓库
- [ ] 执行 `vercel` 部署
- [ ] 执行 `vercel --prod` 生产部署
- [ ] 测试访问域名

**时间**: 15-30分钟

---

### 方案3: 云服务器部署

- [ ] 购买云服务器
- [ ] 配置安全组 (开放80/443端口)
- [ ] SSH连接服务器
- [ ] 安装Node.js (`nvm install --lts`)
- [ ] 上传项目代码
- [ ] 使用PM2启动应用
- [ ] 安装并配置Nginx
- [ ] 配置域名解析
- [ ] 安装SSL证书
- [ ] 测试访问

**时间**: 2-6小时

---

## 🔧 常用命令速查

### 本地开发
```bash
# 启动服务
node server.js

# 或使用PM2 (推荐)
pm2 start server.js --name app-ui
pm2 logs app-ui
pm2 stop app-ui
pm2 restart app-ui
```

### 云服务器管理
```bash
# SSH连接
ssh root@your-server-ip

# 查看服务状态
pm2 status
systemctl status nginx

# 查看日志
pm2 logs
tail -f /var/log/nginx/error.log

# 重启服务
pm2 restart app-ui
systemctl reload nginx
```

### 域名和SSL
```bash
# 查看DNS解析
nslookup your-domain.com
ping your-domain.com

# SSL证书续期
sudo certbot renew
```

---

## ⚠️ 常见问题

### 1. 端口被占用
```bash
# Mac/Linux
lsof -i :1000

# Windows
netstat -ano | findstr :1000

# 杀死进程
kill -9 <PID>
```

### 2. 权限问题
```bash
# 使用sudo执行需要权限的命令
sudo npm install -g pm2
sudo systemctl start nginx
```

### 3. 防火墙问题
```bash
# UFW (Ubuntu)
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# 检查防火墙状态
sudo ufw status
```

### 4. Nginx 502错误
```bash
# 检查Node.js应用是否运行
pm2 status

# 重启应用
pm2 restart app-ui

# 检查端口配置
netstat -tlnp | grep :1000
```

### 5. SSL证书问题
```bash
# 检查证书
sudo certbot certificates

# 手动续期
sudo certbot renew --force-renewal
```

---

## 📞 获取帮助

1. **查看日志**: 大部分问题都可以从日志中找到原因
2. **官方文档**: 查阅相关平台的官方文档
3. **搜索引擎**: 搜索错误信息
4. **社区支持**: GitHub Issues、Stack Overflow

---

## 🎉 成功部署后

1. **测试访问**: 在不同设备上测试访问
2. **配置监控**: 设置监控告警
3. **定期备份**: 配置自动备份
4. **性能优化**: 根据实际使用情况优化
5. **安全加固**: 定期更新系统和依赖

---

## 📚 相关文档

- `CLOUD_DEPLOYMENT_GUIDE.md` - 云服务器完整部署指南
- `QUICK_DEPLOYMENT.md` - 各大云平台快速部署
- `FRP_TUNNELING.md` - 内网穿透方案
- `README.md` - 项目说明
