export interface UserProfile {
  id: number
  username: string
  email: string
  full_name?: string
  roles: string[]
  permissions: string[]
}

export const useAuth = () => {
  const config = useRuntimeConfig()

  const token = useState<string | null>('auth_token', () => {
    if (import.meta.client) {
      return localStorage.getItem('token') || null
    }
    return null
  })

  const user = useState<UserProfile | null>('auth_user', () => {
    if (import.meta.client) {
      const stored = localStorage.getItem('user')
      return stored ? JSON.parse(stored) : null
    }
    return null
  })

  const idleTimeoutMinutes = useState<number>('auth_idle_minutes', () => {
    if (import.meta.client) {
      const stored = Number(localStorage.getItem('idle_timeout_minutes') || '120')
      return Number.isFinite(stored) && stored > 0 ? stored : 120
    }
    return 120
  })

  const lastActivityAt = useState<number>('auth_last_activity', () => {
    if (import.meta.client) {
      const stored = Number(localStorage.getItem('last_activity_at') || '0')
      return Number.isFinite(stored) && stored > 0 ? stored : Date.now()
    }
    return Date.now()
  })

  const isAuthenticated = computed(() => !!token.value)

  const setIdleTimeoutMinutes = (minutes?: number) => {
    if (minutes && Number.isFinite(minutes) && minutes > 0) {
      idleTimeoutMinutes.value = minutes
      if (import.meta.client) {
        localStorage.setItem('idle_timeout_minutes', String(minutes))
      }
    }
  }

  const touchActivity = (force = false) => {
    if (!import.meta.client || !token.value) return
    const now = Date.now()
    if (!force && now - lastActivityAt.value < 5000) return
    lastActivityAt.value = now
    localStorage.setItem('last_activity_at', String(now))
  }

  const checkIdleExpired = (): boolean => {
    if (!import.meta.client || !token.value) return false
    const storedLast = Number(localStorage.getItem('last_activity_at') || String(lastActivityAt.value || 0))
    if (!storedLast) return false
    const timeoutMs = (idleTimeoutMinutes.value || 120) * 60 * 1000
    return (Date.now() - storedLast) > timeoutMs
  }

  const setAuth = (newToken: string, newUser: UserProfile, timeoutMinutes?: number) => {
    token.value = newToken
    user.value = newUser
    if (import.meta.client) {
      localStorage.setItem('token', newToken)
      localStorage.setItem('user', JSON.stringify(newUser))
    }
    setIdleTimeoutMinutes(timeoutMinutes)
    touchActivity(true)
  }

  const logout = (reason?: string, shouldNavigate = true) => {
    const activeToken = token.value
    if (import.meta.client && activeToken) {
      const apiBase = config.public.apiBase || 'http://localhost:8000/api'
      fetch(`${apiBase}/auth/logout`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${activeToken}` },
        keepalive: true
      }).catch(() => {})
    }

    token.value = null
    user.value = null
    if (import.meta.client) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      localStorage.removeItem('last_activity_at')
      localStorage.removeItem('idle_timeout_minutes')
    }
    if (shouldNavigate) {
      if (reason) {
        navigateTo({ path: '/login', query: { reason } })
      } else {
        navigateTo('/login')
      }
    }
  }

  const hasPermission = (permissionCode: string): boolean => {
    if (!user.value) return false
    if (user.value.roles.includes('ADMIN')) return true
    return user.value.permissions.includes(permissionCode)
  }

  const hasRole = (roleName: string): boolean => {
    if (!user.value) return false
    return user.value.roles.includes(roleName)
  }

  return {
    token,
    user,
    idleTimeoutMinutes,
    lastActivityAt,
    isAuthenticated,
    setAuth,
    setIdleTimeoutMinutes,
    touchActivity,
    checkIdleExpired,
    logout,
    hasPermission,
    hasRole
  }
}
