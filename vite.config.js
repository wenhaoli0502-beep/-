import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  build: {
    // 代码分包优化
    rollupOptions: {
      output: {
        manualChunks: {
          'vue-vendor': ['vue', 'vue-router'],
          'gsap': ['gsap']
        }
      }
    },
    // terser 压缩（比 esbuild 压缩率高 ~15%，用于生产构建）
    minify: 'terser',
    terserOptions: {
      compress: {
        drop_console: true,
        drop_debugger: true,
        pure_funcs: ['console.log']
      }
    },
    // 分块大小警告阈值
    chunkSizeWarningLimit: 1000,
    // 生产环境关闭 source map
    sourcemap: false,
    // 启用 CSS 代码分割
    cssCodeSplit: true,
    // 资源内联阈值（4KB 以下内联为 base64）
    assetsInlineLimit: 4096,
    // 输出目录清理
    emptyOutDir: true,
    // 打包报告（分析包大小时临时启用）
    reportCompressedSize: true
  },
  // CSS 代码分割
  css: {
    codeSplit: true,
    devSourcemap: false
  },
  // 开发服务器配置
  server: {
    host: '0.0.0.0',
    port: 5173
  }
})