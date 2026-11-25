// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  ssr: false, // SPA Mode untuk dashboard interaktif real-time (CCTV MJPEG, Network live ping, Video Editor)
  css: [
    '~/assets/css/style.css',
    '~/assets/css/sidebar.css',
    '~/assets/css/topbar.css',
    '~/assets/css/dashboard.css',
    '~/assets/css/popup-modal.css',
    '~/assets/css/home-control.css',
    '~/assets/css/scheduler.css',
    '~/assets/css/login.css',
    '~/assets/css/video-cutter.css',
    '~/assets/css/youtube.css',
    '~/assets/css/network.css'
  ],
  app: {
    head: {
      title: 'Project YOU - RBAC, Video, CCTV & Network',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        { name: 'description', content: 'Project YOU: Video Editor, AI Clipper, YouTube Publisher, CCTV Monitor & Network Monitor with RBAC' }
      ],
      link: [
        { rel: 'icon', type: 'image/x-icon', href: '/favicon.ico' }
      ]
    }
  },
  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:8000/api',
      backendBase: process.env.NUXT_PUBLIC_BACKEND_BASE || 'http://localhost:8000'
    }
  },
  devtools: { enabled: false }
})
