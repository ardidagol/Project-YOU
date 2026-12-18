<template>
  <div class="app-container">
    <!-- Komponen Sidebar Kiri -->
    <Sidebar />

    <!-- Konten Utama Kanan -->
    <div class="main-content">
      <!-- Topbar Header Bar -->
      <Topbar />

      <!-- Konten Halaman Aktif -->
      <main class="page-body">
        <slot />
      </main>
    </div>
  </div>
</template>

<script setup>
const { token, user, isAuthenticated, checkIdleExpired, touchActivity, setIdleTimeoutMinutes, lastActivityAt, logout } = useAuth()
const { apiFetch } = useApi()
const route = useRoute()

let idleInterval = null
const activityEvents = ['mousemove', 'mousedown', 'keydown', 'scroll', 'touchstart']

const handleUserActivity = () => {
  if (!isAuthenticated.value) return
  if (checkIdleExpired()) {
    logout('idle')
    return
  }
  touchActivity()
}

const handleVisibilityChange = () => {
  if (document.visibilityState === 'visible') {
    handleUserActivity()
  }
}

const handleStorageSync = (e) => {
  if (e.key === 'token' && !e.newValue) {
    token.value = null
    user.value = null
    navigateTo('/login')
  } else if (e.key === 'last_activity_at' && e.newValue) {
    const parsed = Number(e.newValue)
    if (Number.isFinite(parsed) && parsed > 0) {
      lastActivityAt.value = parsed
    }
  }
}

onMounted(async () => {
  if (!isAuthenticated.value && route.path !== '/login') {
    navigateTo('/login')
    return
  }

  if (checkIdleExpired()) {
    logout('idle')
    return
  }

  touchActivity(true)

  // Sinkronkan timeout idle terbaru dari server & validasi sesi
  apiFetch('/auth/me')
    .then((me) => {
      if (me?.idle_timeout_minutes) {
        setIdleTimeoutMinutes(me.idle_timeout_minutes)
      }
      if (me) {
        user.value = me
      }
    })
    .catch(() => {})

  activityEvents.forEach((evt) => {
    window.addEventListener(evt, handleUserActivity, { passive: true })
  })
  document.addEventListener('visibilitychange', handleVisibilityChange)
  window.addEventListener('storage', handleStorageSync)

  idleInterval = setInterval(() => {
    if (isAuthenticated.value && checkIdleExpired()) {
      logout('idle')
    }
  }, 15000)
})

onUnmounted(() => {
  activityEvents.forEach((evt) => {
    window.removeEventListener(evt, handleUserActivity)
  })
  document.removeEventListener('visibilitychange', handleVisibilityChange)
  window.removeEventListener('storage', handleStorageSync)
  if (idleInterval) {
    clearInterval(idleInterval)
    idleInterval = null
  }
})
</script>
