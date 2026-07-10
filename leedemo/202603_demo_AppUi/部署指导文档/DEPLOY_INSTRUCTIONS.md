# 🚀 项目部署到公网的完整步骤

## 📋 方案概述

本项目已准备好部署到Vercel平台,可以获得免费的公网访问地址和自动HTTPS证书。

**部署后的访问地址示例**: `https://app-ui-你的项目名.vercel.app`

---

## 🎯 方案选择

### 方案1: Vercel部署 (强烈推荐) ⭐

**优点**:
- ✅ 完全免费,不限流量
- ✅ 自动HTTPS证书
- ✅ 全球CDN加速
- ✅ 自动部署(推送代码自动更新)
- ✅ 自定义域名支持
- ✅ 国内访问速度较快

**预计时间**: 5-10分钟

---

## 📝 详细部署步骤

### 第一步: 安装Vercel CLI

在终端执行以下命令:

```bash
# 使用npm安装
npm install -g vercel

# 如果提示权限问题,使用sudo
sudo npm install -g vercel
```

### 第二步: 初始化部署

在项目目录执行:

```bash
cd /Users/Zhuanz/2026_project/202603_demo_AppUi
vercel
```

**操作提示**:
1. Vercel会打开浏览器进行登录
2. 使用GitHub、GitLab或Email账号登录
3. 回到终端,按照提示操作

**终端交互示例**:
```
? Set up and deploy "~/2026_project/202603_demo_AppUi"? [Y/n] y
? Which scope do you want to deploy to? 你的用户名
? Link to existing project? [y/N] n
? What's your project's name? app-ui
? In which directory is your code located? ./
```

### 第三步: 生产环境部署

预览部署成功后,执行生产环境部署:

```bash
vercel --prod
```

### 第四步: 获取访问地址

部署成功后,终端会显示类似以下信息:

```
✅ Production: https://app-ui-你的项目名.vercel.app [3m]
```

**这就是你的公网访问地址!** 🎉

### 第五步: 测试访问

在浏览器中访问显示的URL,确保可以正常打开。

---

## 🔗 快速访问链接

部署完成后,你会获得以下访问地址:

1. **主页**: `https://app-ui-你的项目名.vercel.app`
2. **工具页面**: `https://app-ui-你的项目名.vercel.app/app.html`

---

## ⚙️ 可选: 配置自定义域名

### 在Vercel配置域名

1. 访问 https://vercel.com/dashboard
2. 选择你的项目
3. 进入 "Settings" → "Domains"
4. 添加你的域名(如 `your-domain.com`)
5. 按照提示配置DNS解析

### DNS配置记录

在域名DNS管理处添加:

| 类型 | 主机记录 | 记录值 | TTL |
|------|---------|--------|-----|
| A | @ | 76.76.21.21 | 600 |
| A | @ | 76.76.21.22 | 600 |
| CNAME | www | cname.vercel-dns.com | 600 |

---

## 🔄 自动部署设置

### 方式1: 通过Git自动部署

1. 将代码推送到GitHub
2. 在Vercel项目中关联GitHub仓库
3. 推送代码后自动触发部署

```bash
# 初始化Git仓库
git init

# 添加文件
git add .

# 提交
git commit -m "Initial commit"

# 添加远程仓库(替换为你的GitHub仓库)
git remote add origin https://github.com/your-username/your-repo.git

# 推送代码
git push -u origin main
```

### 方式2: 手动更新部署

每次更新代码后,在项目目录执行:

```bash
vercel --prod
```

---

## 📊 部署管理

### 查看部署状态

```bash
# 查看部署列表
vercel list

# 查看项目信息
vercel inspect

# 查看日志
vercel logs
```

### 删除部署

```bash
# 删除预览部署
vercel rm --yes

# 或在Vercel控制台手动删除
```

---

## 🛡️ 安全配置

### 环境变量(如需要)

在Vercel控制台添加环境变量:
1. 项目 → Settings → Environment Variables
2. 添加变量名和值
3. 部署时自动注入

### 访问控制(可选)

在 `vercel.json` 中添加:

```json
{
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        {
          "key": "X-Frame-Options",
          "value": "SAMEORIGIN"
        },
        {
          "key": "X-Content-Type-Options",
          "value": "nosniff"
        }
      ]
    }
  ]
}
```

---

## ⚠️ 常见问题

### 1. 端口绑定错误

**问题**: Error: listen EADDRINUSE: address already in use

**解决**: 静态部署不需要Node.js服务器,Vercel会自动处理静态文件服务。

### 2. 构建失败

**问题**: Build failed with error

**解决**: 检查 `vercel.json` 配置是否正确。

### 3. 访问404

**问题**: 部署后访问404

**解决**:
- 确认文件名正确(区分大小写)
- 检查 `.gitignore` 是否忽略了必要文件
- 重新部署: `vercel --prod`

### 4. HTTPS证书未生效

**问题**: HTTPS证书未立即生效

**解决**: 证书通常在几分钟内自动签发,请稍等片刻。

---

## 📞 获取帮助

- **Vercel文档**: https://vercel.com/docs
- **Vercel支持**: support@vercel.com
- **社区论坛**: https://github.com/vercel/vercel/discussions

---

## ✅ 部署检查清单

- [ ] 安装Vercel CLI
- [ ] 登录Vercel账号
- [ ] 执行 `vercel` 预览部署
- [ ] 执行 `vercel --prod` 生产部署
- [ ] 获取访问地址
- [ ] 测试访问主页和工具页面
- [ ] [可选] 配置自定义域名
- [ ] [可选] 设置Git自动部署

---

## 🎉 部署成功后

恭喜!你的应用现在已经可以通过互联网访问了!

**下一步**:
1. 分享URL给你的朋友
2. 监控访问情况
3. 根据需要优化性能
4. 添加更多功能

---

## 📚 其他部署方案

如果Vercel不适合,你也可以尝试:

- **Netlify**: `npx netlify-cli deploy --prod`
- **GitHub Pages**: 使用gh-pages分支部署
- **CloudBase**: `tcb hosting deploy`
- **自己搭建服务器**: 参考 `CLOUD_DEPLOYMENT_GUIDE.md`
