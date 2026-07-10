#!/bin/bash

# 部署包准备脚本
# 创建一个干净的部署文件夹

echo "🚀 准备部署包..."

# 创建部署目录
mkdir -p deploy-package

# 复制必要文件
echo "📦 复制文件..."
cp index.html deploy-package/
cp app.html deploy-package/
cp styles.css deploy-package/
cp home-styles.css deploy-package/
cp app.js deploy-package/
cp home.js deploy-package/

# 创建README
cat > deploy-package/README.md << 'EOF'
# APP-UI 部署包

这是部署到Netlify/Vercel的完整文件。

## 快速部署

### Netlify (推荐 - 30秒)
1. 访问 https://app.netlify.com
2. 登录
3. 拖拽此文件夹到浏览器
4. 完成!

### Vercel
1. 访问 https://vercel.com/new
2. 上传此文件夹
3. 完成!

## 访问地址
部署后会获得类似 https://xxx.netlify.app 的公网地址
EOF

echo "✅ 部署包准备完成!"
echo ""
echo "📁 部署包位置: $(pwd)/deploy-package"
echo ""
echo "🚀 下一步:"
echo "1. 访问 https://app.netlify.com"
echo "2. 登录"
echo "3. 拖拽 deploy-package 文件夹到浏览器"
echo ""
echo "✨ 30秒即可完成部署!"
