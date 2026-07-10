# 快速部署方案 - 云平台一键部署

## 🚀 方案二:使用云平台一键部署

### 1. CloudBase腾讯云 (推荐)

#### 优点
- 免费额度:每月2GB免费数据库+CDN流量
- 自动HTTPS
- 全球加速
- 免运维

#### 部署步骤

**步骤1: 准备项目**
```bash
# 安装CloudBase CLI
npm install -g @cloudbase/cli

# 登录
tcb login

# 创建项目
tcb init
```

**步骤2: 创建托管配置**
创建 `cloudbaserc.json`:
```json
{
  "envId": "your-env-id",
  "version": "2.0",
  "$schema": "https://framework-1258016615.tcloudbaseapp.com/schema/latest.json",
  "framework": {
    "name": "app-ui",
    "plugins": {}
  },
  "functionRoot": "./cloudfunctions",
  "functions": [],
  "hosting": {
    "root": ".",
    "ignore": [
      ".git",
      ".gitignore",
      "node_modules",
      "cloudbaserc.js",
      ".cloudbaserc"
    ]
  }
}
```

**步骤3: 部署**
```bash
# 部署静态网站
tcb hosting deploy

# 访问地址
# https://your-env-id.service.tcloudbase.com
```

---

### 2. Vercel (推荐)

#### 优点
- 完全免费
- 自动HTTPS
- 全球CDN
- 自动部署(Git集成)

#### 部署步骤

**步骤1: 安装Vercel CLI**
```bash
npm install -g vercel
```

**步骤2: 部署**
```bash
# 在项目目录执行
vercel

# 按提示操作:
# - 设置项目名称
# - 是否修改默认配置: No
# - 部署到哪个目录: ./

# 生产环境部署
vercel --prod
```

**步骤3: 配置自定义域名 (可选)**
```bash
# 添加域名
vercel domains add your-domain.com
```

**步骤4: 自动部署配置**
创建 `vercel.json`:
```json
{
  "version": 2,
  "name": "app-ui",
  "builds": [
    {
      "src": "server.js",
      "use": "@vercel/node"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "/server.js"
    }
  ]
}
```

---

### 3. Netlify

#### 优点
- 免费额度丰富
- 自动HTTPS
- 表单功能
- Serverless Functions

#### 部署步骤

**步骤1: 准备部署文件**

创建 `netlify.toml`:
```toml
[build]
  publish = "."

[[redirects]]
  from = "/*"
  to = "/"
  status = 200
```

创建 `.netlify/server.js` (对于Node.js):
```javascript
const server = require('./server.js');
module.exports = server;
```

**步骤2: 部署**

方式1: 通过Git集成
1. 将代码推送到GitHub
2. 在Netlify创建新站点
3. 关联GitHub仓库
4. 自动部署

方式2: 通过CLI
```bash
npm install -g netlify-cli
netlify login
netlify deploy --prod
```

---

### 4. GitHub Pages

#### 优点
- 完全免费
- 支持自定义域名
- 与GitHub集成

#### 局限性
- 仅支持静态网站
- 不支持Node.js后端

#### 部署步骤

**步骤1: 修改项目结构**
由于你的项目有Node.js服务器,需要改为纯静态:
```bash
# 将主要入口改为index.html
# 不需要server.js
```

**步骤2: 创建gh-pages分支**
```bash
# 在项目目录
git checkout -b gh-pages
git add .
git commit -m "Deploy to GitHub Pages"
git push origin gh-pages
```

**步骤3: 配置GitHub Pages**
1. 进入GitHub仓库设置
2. 找到"Pages"选项
3. 选择`gh-pages`分支
4. 访问: `https://your-username.github.io/repository-name`

---

### 5. 腾讯云EdgeOne Pages

#### 优点
- 全球加速
- 自动HTTPS
- 边缘函数
- 免费额度

#### 部署步骤

**步骤1: 准备配置**
创建 `edgeone.config.json`:
```json
{
  "version": "1.0",
  "name": "app-ui",
  "build": {
    "command": "",
    "output": "."
  },
  "routes": [
    {
      "path": "/*",
      "rewrite": "/index.html"
    }
  ]
}
```

**步骤2: 部署**
通过腾讯云控制台或CLI部署

---

## 📊 方案对比

| 平台 | 免费额度 | HTTPS | 自定义域名 | 后端支持 | 部署难度 |
|------|---------|-------|-----------|---------|---------|
| CloudBase | 2GB | ✓ | ✓ | ✓ | 简单 |
| Vercel | 100GB | ✓ | ✓ | ✓ | 最简单 |
| Netlify | 100GB | ✓ | ✓ | ✓ | 简单 |
| GitHub Pages | 1GB | ✓ | ✓ | ✗ | 简单 |
| EdgeOne Pages | 10GB | ✓ | ✓ | ✓ | 简单 |

## 💡 选择建议

- **推荐使用Vercel**: 完全免费,配置简单,自动部署
- **国内访问优化**: 选择CloudBase
- **需要Serverless**: 选择Netlify
- **纯静态项目**: 选择GitHub Pages
- **全球加速**: 选择EdgeOne Pages
