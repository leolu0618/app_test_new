# ============================================================
# Midscene 云内一体化镜像
# 基础: Debian 12 slim (兼容 Oracle Linux 7 内核 3.10)
# 内含: Python 3.11 + Node 20 + Chrome stable + Xvfb + 项目代码 + 适配层
# 启动: 适配层(:5002) + 后端 Flask(:5001) + 前端 Vite(:5173)
# ============================================================
FROM python:3.11-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple \
    PIP_TRUSTED_HOST=pypi.tuna.tsinghua.edu.cn \
    NPM_CONFIG_REGISTRY=https://registry.npmmirror.com \
    PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 \
    LANG=C.UTF-8 \
    TZ=Asia/Shanghai

# 1) 换 apt 源到清华镜像(国内构建更稳),装系统依赖 + Chrome + Node + Xvfb
RUN sed -i 's|http://deb.debian.org|https://mirrors.tuna.tsinghua.edu.cn|g; s|http://security.debian.org|https://mirrors.tuna.tsinghua.edu.cn|g' /etc/apt/sources.list.d/*.sources 2>/dev/null || true && \
    apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates curl gnupg wget xvfb procps \
        fonts-noto-cjk fonts-liberation \
        libnss3 libatk-bridge2.0-0 libdrm2 libxkbcommon0 libxcomposite1 \
        libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2 \
        libpangocairo-1.0-0 libpango-1.0-0 libcairo2 libcups2 libdbus-1-3 \
        libatk1.0-0 libgtk-3-0 libxss1 \
    && wget -q https://mirrors.tuna.tsinghua.edu.cn/google/chrome/deb/pool/main/g/google-chrome-stable/google-chrome-stable_141.0.7390.107-1_amd64.deb -O /tmp/chrome.deb \
       || wget -q https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb -O /tmp/chrome.deb \
    && apt-get install -y /tmp/chrome.deb && rm /tmp/chrome.deb \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# 2) Python 依赖(后端 Flask + 适配层)
RUN pip install --no-cache-dir flask==2.3.3 flask-cors==4.0.0 requests Pillow gunicorn

# 3) 拷源码
WORKDIR /app
COPY backend/  /app/backend/
COPY frontend/ /app/frontend/
COPY bank_vlm_adapter.py /app/
COPY entrypoint.sh /app/

# 4) 后端 Node 执行器依赖(--no-progress 关闭进度条但保留日志,--prefer-offline 用 cache)
WORKDIR /app/backend/midscene_poc
RUN npm config set registry https://registry.npmmirror.com \
 && npm install --no-audit --no-fund --no-progress --prefer-offline --loglevel=http

# 5) 前端依赖 + build
WORKDIR /app/frontend
RUN npm install --no-audit --no-fund --no-progress --prefer-offline --loglevel=http \
 && npm run build \
 && npm install -g serve --no-audit --no-fund

# 6) 适配层 .env 默认值
WORKDIR /app/backend/midscene_poc
RUN cp .env.example .env && \
    sed -i 's|MIDSCENE_MODEL_BASE_URL=.*|MIDSCENE_MODEL_BASE_URL=http://127.0.0.1:5002/v1|' .env && \
    sed -i 's|MIDSCENE_MODEL_API_KEY=.*|MIDSCENE_MODEL_API_KEY=anything|' .env && \
    sed -i 's|MIDSCENE_MODEL_NAME=.*|MIDSCENE_MODEL_NAME=QWEN3.5-27B-V20260417|' .env && \
    sed -i 's|MIDSCENE_MODEL_FAMILY=.*|MIDSCENE_MODEL_FAMILY=qwen2.5-vl|' .env

WORKDIR /app
RUN chmod +x entrypoint.sh

EXPOSE 5001 5002 5173

CMD ["./entrypoint.sh"]
