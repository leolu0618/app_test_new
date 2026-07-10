# 🚀 腾讯云服务器部署指南

本指南提供在腾讯云服务器上部署应用程序的完整步骤，适用于您刚申请的腾讯云服务器资源。

---

## 📋 目录
1. [准备工作](#准备工作)
2. [连接服务器](#连接服务器)
3. [服务器初始化](#服务器初始化)
4. [安装Web服务器](#安装web服务器)
5. [部署应用程序](#部署应用程序)
6. [配置域名（可选）](#配置域名可选)
7. [安全设置](#安全设置)
8. [部署验证](#部署验证)
9. [常见问题排查](#常见问题排查)

---

## 准备工作

### 1.1 获取服务器信息

登录腾讯云控制台，进入 **云服务器CVM** 管理页面，找到您刚创建的实例，记录以下信息：

| 信息项 | 说明 | 示例 |
|--------|------|------|
| **公网IP地址** | 服务器的公共IP地址 | 123.45.67.89 |
| **实例ID** | 服务器的唯一标识 | ins-12345678 |
| **登录方式** | 密码登录或密钥登录 | 密码登录 |
| **登录密码** | 服务器登录密码 | 您设置的密码 |
| **操作系统** | 服务器的操作系统 | Ubuntu 20.04 LTS |

### 1.2 检查安全组设置

**重要！** 确保安全组已开放以下端口：

| 端口 | 协议 | 用途 |
|------|------|------|
| 22 | TCP | SSH远程连接 |
| 80 | TCP | HTTP访问 |
| 443 | TCP | HTTPS访问（可选） |

**操作步骤**：
1. 在腾讯云控制台，进入 **云服务器CVM** → **安全组**
2. 找到您服务器使用的安全组
3. 点击 **配置规则**
4. 确保入站规则包含上述端口
5. 如果没有，点击 **添加规则** 进行添加

---

## 连接服务器

### 2.1 Windows系统连接（推荐）

**方法一：使用Windows PowerShell**
1. 按 `Win + X`，选择 **Windows PowerShell** 或 **终端**
2. 输入以下命令：
   ```bash
   ssh root@您的公网IP
   ```
   例如：
   ```bash
   ssh root@123.45.67.89
   ```
3. 首次连接会提示确认，输入 `yes` 并按回车
4. 输入您的服务器登录密码（输入时不会显示，输完按回车）

**方法二：使用Xshell（更友好）**
1. 下载并安装Xshell：https://www.xshell.com/zh/xshell/
2. 打开Xshell
3. 点击 **文件** → **新建**
4. 填写：
   - **名称**：腾讯云服务器
   - **主机**：您的公网IP
   - **端口**：22
5. 点击 **连接**
6. 输入用户名：`root`
7. 输入密码
8. 点击 **确定**

### 2.2 macOS/Linux系统连接

打开终端，输入：
```bash
ssh root@您的公网IP
```

---

## 服务器初始化

连接成功后，您会看到命令行提示符：
```
root@hostname:~#
```

### 3.1 更新系统

```bash
# 更新包列表
apt update

# 更新系统包
apt upgrade -y

# 安装常用工具
apt install -y wget curl vim git unzip zip
```

### 3.2 设置时区

```bash
# 设置为中国时区
timedatectl set-timezone Asia/Shanghai

# 验证时区
date
```

### 3.3 创建非root用户（推荐）

为了安全起见，建议创建一个非root用户进行日常操作：

```bash
# 创建用户
adduser deploy

# 添加到sudo组
usermod -aG sudo deploy

# 切换到新用户
su - deploy
```

---

## 安装Web服务器

### 4.1 安装Nginx

```bash
# 安装Nginx
apt install -y nginx

# 启动Nginx
systemctl start nginx

# 设置开机自启
systemctl enable nginx

# 检查Nginx状态
systemctl status nginx
```

### 4.2 验证Nginx安装

在浏览器中访问：
```
http://您的公网IP
```

如果看到Nginx的欢迎页面，说明安装成功！

---

## 部署应用程序

### 5.1 下载项目文件

**方法一：使用Git克隆（推荐）**

```bash
# 进入网站根目录
cd /var/www/html

# 删除默认文件
sudo rm -rf *

# 克隆您的Gitee仓库
sudo git clone https://gitee.com/power780/app-ui-test-tool.git .

# 查看文件ls -la
```

**方法二：使用SCP上传（本地执行）**

在您的本地电脑执行：

```bash
# 进入项目目录
cd e:\2026_trae\APP-UI

# 上传所有文件到服务器
scp -r * root@您的公网IP:/var/www/html/
```

### 5.2 设置文件权限

```bash
# 设置文件所有者
sudo chown -R www-data:www-data /var/www/html

# 设置文件权限
sudo chmod -R 755 /var/www/html
```

### 5.3 配置Nginx

**创建配置文件**：

```bash
sudo vim /etc/nginx/sites-available/app-ui-test-tool
```

**粘贴以下内容**（按 `i` 进入插入模式）：

```nginx
server {
    listen 80;
    server_name 您的公网IP;

    root /var/www/html;
    index index.html;

    location / {
        try_files $uri $uri/ =404;
    }

    # 配置静态文件缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico)$ {
        expires 30d;
        add_header Cache-Control "public, no-transform";
    }
}
```

**保存并退出**：
- 按 `Esc` 退出插入模式
- 输入 `:wq` 保存并退出

**启用配置**：

```bash
# 创建软链接
sudo ln -s /etc/nginx/sites-available/app-ui-test-tool /etc/nginx/sites-enabled/

# 删除默认配置
sudo rm -f /etc/nginx/sites-enabled/default

# 测试Nginx配置
sudo nginx -t

# 重启Nginx
sudo systemctl restart nginx
```

---

## 配置域名（可选）

如果您有域名，可以配置域名指向服务器：

### 6.1 域名解析设置

1. 登录您的域名注册商控制台
2. 找到 **域名解析** 或 **DNS设置**
3. 添加A记录：
   - **主机记录**：`www` 或 `@`（根域名）
   - **记录类型**：`A`
   - **记录值**：您的服务器公网IP
   - **TTL**：默认或设置为300秒

### 6.2 更新Nginx配置

```bash
sudo vim /etc/nginx/sites-available/app-ui-test-tool
```

将 `server_name` 改为您的域名：

```nginx
server_name your-domain.com www.your-domain.com;
```

**重启Nginx**：
```bash
sudo systemctl restart nginx
```

### 6.3 配置HTTPS（推荐）

使用Let's Encrypt获取免费SSL证书：

```bash
# 安装Certbot
apt install -y certbot python3-certbot-nginx

# 获取证书
certbot --nginx -d your-domain.com -d www.your-domain.com

# 按照提示操作
```

---

## 安全设置

### 7.1 配置防火墙

```bash
# 安装UFW
apt install -y ufw

# 允许必要端口
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp

# 启用防火墙
ufw enable

# 检查状态
ufw status
```

### 7.2 禁用root远程登录（推荐）

```bash
# 编辑SSH配置
sudo vim /etc/ssh/sshd_config
```

找到并修改：
```
PermitRootLogin no
```

**重启SSH服务**：
```bash
sudo systemctl restart sshd
```

### 7.3 定期更新系统

创建自动更新脚本：

```bash
sudo vim /etc/cron.weekly/update-system
```

添加以下内容：
```bash
#!/bin/bash
apt update && apt upgrade -y && apt autoremove -y
```

**设置执行权限**：
```bash
sudo chmod +x /etc/cron.weekly/update-system
```

---

## 部署验证

### 8.1 访问测试

1. 打开浏览器，访问：
   - **IP地址**：`http://您的公网IP`
   - **域名**（如果配置）：`http://您的域名`

2. 验证内容：
   - 首页是否正常显示
   - 点击"进入工具"是否能打开app.html
   - 所有链接是否正常
   - 功能是否正常工作

### 8.2 性能测试

**使用curl测试响应时间**：
```bash
curl -o /dev/null -s -w "%{time_total}\n" http://您的公网IP
```

**使用ab测试并发性能**：
```bash
# 安装Apache Bench
apt install -y apache2-utils

# 测试100个请求，10个并发
ab -n 100 -c 10 http://您的公网IP/
```

---

## 常见问题排查

### 问题1：无法访问网站

**可能原因**：
- 安全组未开放80端口
- Nginx未启动
- 防火墙阻止
- 配置文件错误

**解决方法**：
```bash
# 检查Nginx状态
systemctl status nginx

# 检查安全组（在腾讯云控制台）
# 确保入方向规则包含：
# - 端口范围：80/80
# - 授权对象：0.0.0.0/0

# 检查防火墙
ufw status

# 测试Nginx配置
nginx -t

# 查看Nginx错误日志
cat /var/log/nginx/error.log
```

### 问题2：样式或图片不显示

**可能原因**：
- 文件路径错误
- 文件权限问题
- 缓存问题

**解决方法**：
```bash
# 检查文件权限
ls -la /var/www/html

# 修复权限
sudo chown -R www-data:www-data /var/www/html
sudo chmod -R 755 /var/www/html

# 清除浏览器缓存
# 按 Ctrl+F5 强制刷新
```

### 问题3：502 Bad Gateway错误

**可能原因**：
- Nginx配置错误
- 端口冲突

**解决方法**：
```bash
# 检查Nginx配置
nginx -t

# 查看错误日志
cat /var/log/nginx/error.log

# 重启Nginx
systemctl restart nginx
```

### 问题4：403 Forbidden错误

**可能原因**：
- 目录权限问题
- SELinux限制（CentOS系统）

**解决方法**：
```bash
# 检查目录权限
ls -la /var/www/

# 修复权限
sudo chown -R www-data:www-data /var/www/html
sudo chmod -R 755 /var/www/html
```

---

## 🔧 维护命令

### 查看服务器状态
```bash
# 查看系统负载
uptime

# 查看内存使用
free -h

# 查看磁盘使用
df -h

# 查看进程
top
```

### Nginx相关命令
```bash
# 启动Nginx
systemctl start nginx

# 停止Nginx
systemctl stop nginx

# 重启Nginx
systemctl restart nginx

# 重新加载配置
systemctl reload nginx

# 查看Nginx状态
systemctl status nginx
```

### 日志查看
```bash
# 查看Nginx访问日志
tail -f /var/log/nginx/access.log

# 查看Nginx错误日志
tail -f /var/log/nginx/error.log
```

---

## 📞 腾讯云支持

如果遇到问题，可以联系腾讯云技术支持：

- **在线支持**：登录腾讯云控制台 → 右上角"支持" → "在线咨询"
- **工单支持**：登录腾讯云控制台 → 右上角"支持" → "提交工单"
- **电话支持**：4009100100（工作日 9:00-18:00）

---

## 📚 参考文档

- [腾讯云CVM官方文档](https://cloud.tencent.com/document/product/213)
- [Nginx官方文档](https://nginx.org/en/docs/)
- [Let's Encrypt官方文档](https://letsencrypt.org/docs/)

---

**祝您部署顺利！** 🎉
