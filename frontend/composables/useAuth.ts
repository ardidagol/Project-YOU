export interface UserProfile {
  id: number
  username: string
  email: string
  full_name?: string
  roles: string[]
  permissions: string[]
}

export const useAuth = () => {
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

  const isAuthenticated = computed(() => !!token.value)

  const setAuth = (newToken: string, newUser: UserProfile) => {
    token.value = newToken
    user.value = newUser
    if (import.meta.client) {
      localStorage.setItem('token', newToken)
      localStorage.setItem('user', JSON.stringify(newUser))
    }
  }

  const logout = () => {
    token.value = null
    user.value = null
    if (import.meta.client) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
    navigateTo('/login')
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
    isAuthenticated,
    setAuth,
    logout,
    hasPermission,
    hasRole
  }
}
