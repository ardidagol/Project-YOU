export default defineNuxtRouteMiddleware((to) => {
  if (!import.meta.client) return

  const { isAuthenticated, checkIdleExpired, logout, touchActivity } = useAuth()

  if (to.path === '/login') {
    if (isAuthenticated.value) {
      if (checkIdleExpired()) {
        logout('idle', false)
        return
      }
      return navigateTo('/')
    }
    return
  }

  if (!isAuthenticated.value) {
    return navigateTo('/login')
  }

  if (checkIdleExpired()) {
    logout('idle', false)
    return navigateTo({ path: '/login', query: { reason: 'idle' } })
  }

  touchActivity()
})
