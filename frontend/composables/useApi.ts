export const useApi = () => {
  const config = useRuntimeConfig()
  const { token, logout } = useAuth()

  const apiFetch = async <T = any>(endpoint: string, options: any = {}): Promise<T> => {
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

    const fullUrl = `${config.public.apiBase}${endpoint.startsWith('/') ? endpoint : '/' + endpoint}`

    try {
      const response = await $fetch<T>(fullUrl, {
        ...options,
        headers
      })
      return response
    } catch (error: any) {
      if (error?.status === 401) {
        // Token kedaluwarsa atau tidak valid
        logout()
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
