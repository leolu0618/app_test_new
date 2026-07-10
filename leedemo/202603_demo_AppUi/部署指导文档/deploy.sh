#!/bin/bash

# APP-UI 一键部署脚本
# 支持Vercel和Netlify平台

echo "🚀 APP-UI 部署脚本"
echo "===================="
echo ""

# 检查是否有Vercel CLI
if command -v vercel &> /dev/null; then
    echo "✅ 检测到Vercel CLI"
    echo ""
    echo "📦 开始部署到Vercel..."
    echo ""

    # 执行部署
    vercel --prod

    if [ $? -eq 0 ]; then
        echo ""
        echo "✅ 部署成功!"
        echo ""
        echo "📝 请查看上方输出的访问地址"
        echo "🌐 你的公网URL应该是: https://app-ui-*.vercel.app"
        echo ""
    else
        echo ""
        echo "❌ 部署失败,请检查错误信息"
        echo ""
    fi

else
    echo "❌ 未检测到Vercel CLI"
    echo ""
    echo "📥 正在安装Vercel CLI..."
    echo ""

    # 安装Vercel CLI
    npm install -g vercel

    if [ $? -eq 0 ]; then
        echo "✅ Vercel CLI 安装成功"
        echo ""
        echo "📦 开始部署..."
        echo ""

        # 执行部署
        vercel --prod

        if [ $? -eq 0 ]; then
            echo ""
            echo "✅ 部署成功!"
            echo ""
            echo "📝 请查看上方输出的访问地址"
            echo "🌐 你的公网URL应该是: https://app-ui-*.vercel.app"
            echo ""
        fi
    else
        echo ""
        echo "❌ 安装失败"
        echo "🔧 请手动执行: npm install -g vercel"
        echo ""
    fi
fi

echo ""
echo "📚 详细文档请查看: DEPLOY_INSTRUCTIONS.md"
echo ""
