# 🚀 Gitee Pages 部署指南

## 快速部署（5分钟搞定）

### 方式一：通过 Gitee 网页界面部署（推荐新手）

#### 1️⃣ 创建新仓库

1. 访问 https://gitee.com/power780
2. 点击右上角 **"+"** → **"新建仓库"**
3. 填写仓库信息：
   - 仓库名称：`app-ui-test-tool`（或您喜欢的名字）
   - 仓库介绍：普惠金融"普惠信贷"UI自动化测试工具
   - 是否开源：**公开**（Gitee Pages要求公开仓库）
   - 初始化仓库：**不要勾选**（我们要上传现有代码）
4. 点击 **"创建"**

#### 2️⃣ 上传代码

1. 在仓库页面，点击 **"上传文件"** 或 **"上传文件夹"**
2. 选择本地项目文件夹 `e:\2026_trae\APP-UI` 中的所有文件
3. 提交信息填写：`初始化项目`
4. 点击 **"提交"**

#### 3️⃣ 开启 Gitee Pages

1. 进入仓库的 **"服务"** → **"Gitee Pages"**
2. 部署分支选择：`master`（或 `main`）
3. 部署目录：**留空**（根目录）
4. 点击 **"启动"**
5. 等待1-2分钟，部署成功后会显示访问地址

#### 4️⃣ 访问您的网站

部署成功后，您会获得类似这样的地址：
```
https://power780.gitee.io/app-ui-test-tool/
```

---

### 方式二：通过 Git 命令行部署（推荐开发者）

#### 1️⃣ 初始化 Git 仓库

在项目目录下打开 PowerShell 或 CMD：

```bash
cd e:\2026_trae\APP-UI
git init
git add .
git commit -m "初始化项目"
```

#### 2️⃣ 关联 Gitee 仓库

```bash
git remote add origin https://gitee.com/power780/app-ui-test-tool.git
git branch -M main
git push -u origin main
```

#### 3️⃣ 开启 Gitee Pages（同方式一第3步）

---

## 📝 重要说明

### 设置首页文件

Gitee Pages 默认会查找以下文件作为首页：
- `index.html`（我们已创建）
- `README.md`

**我们的首页结构：**
- `home.html` - 工具介绍首页
- `index.html` - 工具主页面

### 自定义首页

如果您希望访问域名时直接显示 `home.html`，有两种方式：

**方式A：重命名文件**
```bash
# 将 home.html 改名为 index.html
# 将原来的 index.html 改名为 tool.html
```

**方式B：使用 index.html 作为跳转页（推荐）**
修改 `index.html`，在 `<head>` 中添加：
```html
<script>
    // 如果需要自动跳转到 home.html
    // window.location.href = 'home.html';
</script>
```

---

## 🎯 访问地址说明

部署成功后，您可以通过以下地址访问：

| 页面 | 访问地址 |
|------|----------|
| 工具首页 | `https://power780.gitee.io/app-ui-test-tool/home.html` |
| 工具主页面 | `https://power780.gitee.io/app-ui-test-tool/index.html` |
| （如果设置了index.html为首页） | `https://power780.gitee.io/app-ui-test-tool/` |

---

## 🔄 更新部署

当您修改了代码后，重新部署非常简单：

### 通过网页界面更新
1. 进入仓库
2. 点击 **"上传文件"**
3. 上传修改后的文件
4. 提交后，Gitee Pages 会自动重新部署

### 通过 Git 命令更新
```bash
git add .
git commit -m "更新描述"
git push
```

---

## 💡 Gitee Pages 优势

✅ **完全免费** - 无需任何费用  
✅ **国内访问** - 速度快，延迟低  
✅ **自动HTTPS** - 免费SSL证书  
✅ **稳定可靠** - 由 Gitee 官方维护  
✅ **无限流量** - 没有带宽限制  
✅ **简单易用** - 几分钟即可完成部署  

---

## ⚠️ 注意事项

1. **仓库必须公开** - Gitee Pages 仅支持公开仓库
2. **文件大小限制** - 单个仓库建议不超过 500MB
3. **更新延迟** - 提交后可能需要 1-2 分钟才能看到更新
4. **清除缓存** - 如果看不到更新，尝试 Ctrl+F5 强制刷新

---

## 🆘 常见问题

**Q: 部署后访问 404？**
A: 检查部署分支是否正确，文件是否在根目录

**Q: 样式显示异常？**
A: 确保 CSS 和 JS 文件路径正确，使用相对路径

**Q: 如何自定义域名？**
A: Gitee Pages 支持自定义域名，需要在设置中配置

---

## 📞 需要帮助？

如果遇到问题，请查看：
- Gitee Pages 官方文档：https://gitee.com/help/articles/4136
- Gitee 帮助中心：https://gitee.com/help
