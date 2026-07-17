import {defineConfig} from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
    plugins: [vue()],
    server: {
        host: "127.0.0.1",
        port: 5174,
        proxy: {
            "/api": {
                target: "http://127.0.0.1:8081",
                changeOrigin: true,
                configure: (proxy) => {
                    proxy.on("proxyReq", (proxyReq) => {
                        proxyReq.setHeader("Cache-Control", "no-cache");
                        proxyReq.setHeader("Connection", "keep-alive");
                    });
                    proxy.on("proxyRes", (proxyRes, req) => {
                        if (req.url?.includes("/query")) {
                            proxyRes.headers["cache-control"] = "no-cache";
                            proxyRes.headers["x-accel-buffering"] = "no";
                        }
                    });
                },
            },
        },
    },
});
