import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    host: true,        // 绑定 0.0.0.0，允许局域网（同 WiFi）其他电脑访问
    port: 5173,
    strictPort: true,  // 固定 5173，被占就报错而不是换端口
  },
})
