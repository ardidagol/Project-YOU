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
          Sistem Terpadu RBAC, Video Clipper, CCTV & Network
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

      <!-- Tombol Cepat Demo Kredensial untuk Pengujian Pemula -->
      <div style="margin-top: 24px; padding-top: 18px; border-top: 1px dashed var(--border-color);">
        <p style="font-size: 12px; font-weight: 700; color: var(--text-gray); text-transform: uppercase; margin-bottom: 10px; text-align: center;">
          ⚡ Tombol Cepat Akun Demo (Untuk Belajar):
        </p>
        <div style="display: flex; gap: 8px; flex-direction: column;">
          <button 
            type="button" 
            class="btn btn-secondary" 
            style="font-size: 12px; padding: 6px 12px; justify-content: space-between;"
            @click="fillCredentials('admin', 'admin123')"
          >
            <span>👑 <strong>ADMIN</strong> (Semua Fitur)</span>
            <span class="badge bg-label-primary">admin / admin123</span>
          </button>

          <button 
            type="button" 
            class="btn btn-secondary" 
            style="font-size: 12px; padding: 6px 12px; justify-content: space-between;"
            @click="fillCredentials('operator', 'operator123')"
          >
            <span>🛠️ <strong>OPERATOR</strong> (Media, CCTV, Network)</span>
            <span class="badge bg-label-info">operator / operator123</span>
          </button>

          <button 
            type="button" 
            class="btn btn-secondary" 
            style="font-size: 12px; padding: 6px 12px; justify-content: space-between;"
            @click="fillCredentials('viewer', 'viewer123')"
          >
            <span>👁️ <strong>VIEWER</strong> (Hanya Lihat Monitor)</span>
            <span class="badge bg-label-secondary">viewer / viewer123</span>
          </button>
        </div>
      </div>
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
  username: 'admin',
  password: 'admin123'
})

const showPassword = ref(false)
const isLoading = ref(false)
const errorMessage = ref('')

const fillCredentials = (u, p) => {
  form.username = u
  form.password = p
  errorMessage.value = ''
}

const handleLogin = async () => {
  isLoading.value = true
  errorMessage.value = ''
  try {
    const res = await apiFetch('/auth/login', {
      method: 'POST',
      body: {
        username: form.username,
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
