export const useApi = () => {
  const config = useRuntimeConfig()
  const { token, logout, touchActivity, checkIdleExpired } = useAuth()

  const apiFetch = async <T = any>(endpoint: string, options: any = {}): Promise<T> => {
    const normalizedPath = endpoint.startsWith('/') ? endpoint : '/' + endpoint
    const isPublicAuthFlow =
      normalizedPath.startsWith('/auth/login') ||
      normalizedPath.startsWith('/auth/captcha') ||
      normalizedPath.startsWith('/auth/forgot-password') ||
      normalizedPath.startsWith('/auth/reset-password')

    if (!isPublicAuthFlow && token.value) {
      if (checkIdleExpired()) {
        logout('idle')
        throw new Error('Sesi berakhir karena tidak aktif.')
      }
      touchActivity()
    }

    const headers: Record<string, string> = {
      ...(options.headers || {})
    }

    if (token.value) {
      headers['Authorization'] = `Bearer ${token.value}`
    }

    // Do not set Content-Type header if sending FormData (browser sets boundary)
    if (!(options.body instanceof FormData) && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json'
    }

    const fullUrl = `${config.public.apiBase}${normalizedPath}`

    try {
      const response = await $fetch<T>(fullUrl, {
        ...options,
        headers
      })
      return response
    } catch (error: any) {
      const statusCode = error?.status ?? error?.response?.status
      if (statusCode === 401 && !isPublicAuthFlow) {
        const detail = String(error?.data?.detail || '').toLowerCase()
        const reason = detail.includes('tidak aktif') ? 'idle' : 'expired'
        logout(reason)
      }
      throw error
    }
  }

  return {
    apiFetch,
    apiBase: config.public.apiBase,
    backendBase: config.public.backendBase
  }
}
