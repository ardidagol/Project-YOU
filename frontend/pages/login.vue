<template>
  <div class="login-wrapper">
    <div class="login-card">
      <!-- Header Brand -->
      <div style="text-align: center; margin-bottom: 28px;">
        <div class="login-icon-box">
          <i class="ti ti-shield-lock" style="font-size: 32px; color: var(--primary);"></i>
        </div>
        <h2 style="font-size: 22px; font-weight: 800; color: var(--text-dark); margin: 12px 0 4px;">
          PROJECT YOU
        </h2>
        <p style="font-size: 13px; color: var(--text-gray); margin: 0;">
          Sistem Terpadu RBAC, Video Editor & YouTube Studio
        </p>
      </div>

      <!-- Alert Pesan Error jika login gagal -->
      <div v-if="errorMessage" class="bg-label-danger" style="padding: 10px 14px; border-radius: 8px; margin-bottom: 18px; font-size: 13px;">
        <i class="ti ti-alert-circle"></i> {{ errorMessage }}
      </div>

      <!-- Form Login -->
      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label class="form-label">Username</label>
          <input 
            type="text" 
            v-model="form.username" 
            class="form-control" 
            placeholder="Masukkan username Anda" 
            required 
          />
        </div>

        <div class="form-group">
          <label class="form-label">Password</label>
          <div style="position: relative;">
            <input 
              :type="showPassword ? 'text' : 'password'" 
              v-model="form.password" 
              class="form-control" 
              placeholder="Masukkan password" 
              required 
            />
            <button 
              type="button" 
              @click="showPassword = !showPassword" 
              style="position: absolute; right: 12px; top: 50%; transform: translateY(-50%); background: none; border: none; cursor: pointer; color: var(--text-gray);"
            >
              <i :class="showPassword ? 'ti ti-eye-off' : 'ti ti-eye'"></i>
            </button>
          </div>
        </div>

        <button 
          type="submit" 
          class="btn btn-primary" 
          style="width: 100%; margin-top: 8px; padding: 11px;"
          :disabled="isLoading"
        >
          <i v-if="isLoading" class="ti ti-loader" style="animation: spin 1s infinite linear;"></i>
          <span>{{ isLoading ? 'Sedang Masuk...' : 'Masuk ke Sistem' }}</span>
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
definePageMeta({
  layout: false // Tidak memakai sidebar di halaman login
})

const { setAuth } = useAuth()
const { apiFetch } = useApi()

const form = reactive({
  username: '',
  password: ''
})

const showPassword = ref(false)
const isLoading = ref(false)
const errorMessage = ref('')

const handleLogin = async () => {
  isLoading.value = true
  errorMessage.value = ''
  try {
    const res = await apiFetch('/auth/login', {
      method: 'POST',
      body: {
        username: form.username.trim(),
        password: form.password
      }
    })

    if (res?.access_token) {
      setAuth(res.access_token, res.user)
      navigateTo('/')
    }
  } catch (err) {
    errorMessage.value = err?.data?.detail || 'Gagal masuk. Periksa kembali username dan password Anda.'
  } finally {
    isLoading.value = false
  }
}
</script>
