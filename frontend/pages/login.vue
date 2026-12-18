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

      <!-- Alert Pesan Sukses (misal setelah reset password) -->
      <div v-if="successMessage" class="bg-label-success" style="padding: 10px 14px; border-radius: 8px; margin-bottom: 18px; font-size: 13px;">
        <i class="ti ti-check"></i> {{ successMessage }}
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
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
            <label class="form-label" style="margin-bottom: 0;">Password</label>
            <button
              type="button"
              @click="openForgotModal"
              style="background: none; border: none; padding: 0; font-size: 12px; font-weight: 600; color: var(--primary); cursor: pointer;"
            >
              Lupa Password?
            </button>
          </div>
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

    <!-- MODAL LUPA PASSWORD / RESET PASSWORD -->
    <div v-if="forgotModal.show" class="modal-backdrop" @click.self="forgotModal.show = false">
      <div class="modal-box" style="max-width: 460px; width: 95%;">
        <div class="modal-header">
          <h3 class="modal-title">
            <i class="ti ti-key text-primary"></i>
            {{ forgotModal.step === 1 ? 'Lupa Password' : 'Verifikasi & Buat Password Baru' }}
          </h3>
          <button type="button" class="btn-close" @click="forgotModal.show = false">&times;</button>
        </div>

        <div v-if="forgotModal.error" class="bg-label-danger" style="padding: 10px 12px; border-radius: 8px; margin-bottom: 14px; font-size: 12px;">
          <i class="ti ti-alert-circle"></i> {{ forgotModal.error }}
        </div>
        <div v-if="forgotModal.info" class="bg-label-success" style="padding: 10px 12px; border-radius: 8px; margin-bottom: 14px; font-size: 12px;">
          <i class="ti ti-info-circle"></i> {{ forgotModal.info }}
        </div>

        <!-- Step 1: Minta Kode Reset -->
        <form v-if="forgotModal.step === 1" @submit.prevent="requestResetCode" class="modal-form">
          <p style="font-size: 13px; color: var(--text-gray); margin: 0;">
            Masukkan <strong>Username</strong> atau <strong>Email</strong> akun Anda untuk membuat kode verifikasi reset 6 digit.
          </p>
          <div class="form-group" style="margin-bottom: 0;">
            <label class="form-label font-semibold">Username atau Email</label>
            <input
              type="text"
              v-model="forgotModal.identifier"
              class="form-control"
              placeholder="Contoh: ardianto atau admin@projectyou.local"
              required
            />
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="forgotModal.show = false">Batal</button>
            <button type="submit" class="btn btn-primary" :disabled="forgotModal.loading">
              <i class="ti ti-send"></i>
              {{ forgotModal.loading ? 'Mengirim...' : 'Minta Kode Reset' }}
            </button>
          </div>
        </form>

        <!-- Step 2: Masukkan Kode + Password Baru + Konfirmasi Password -->
        <form v-else @submit.prevent="submitForgotReset" class="modal-form">
          <div class="form-group" style="margin-bottom: 0;">
            <label class="form-label font-semibold">Kode Verifikasi (6 Digit)</label>
            <input
              type="text"
              v-model="forgotModal.reset_code"
              class="form-control"
              placeholder="Masukkan 6 digit kode dari email / log server"
              maxlength="6"
              required
            />
          </div>

          <div class="form-group" style="margin-bottom: 0;">
            <label class="form-label font-semibold">Password Baru</label>
            <input
              :type="forgotModal.showPwd ? 'text' : 'password'"
              v-model="forgotModal.new_password"
              class="form-control"
              placeholder="Minimal 4 karakter"
              required
            />
          </div>

          <div class="form-group" style="margin-bottom: 0;">
            <label class="form-label font-semibold">Konfirmasi Password Baru</label>
            <input
              :type="forgotModal.showPwd ? 'text' : 'password'"
              v-model="forgotModal.confirm_password"
              class="form-control"
              placeholder="Ketik ulang password baru"
              required
            />
            <small
              v-if="forgotModal.confirm_password && forgotModal.new_password !== forgotModal.confirm_password"
              class="text-danger"
              style="display: block; margin-top: 4px; font-size: 11px;"
            >
              Konfirmasi password belum cocok.
            </small>
          </div>

          <label style="display: flex; align-items: center; gap: 6px; font-size: 12px; color: var(--text-gray); cursor: pointer;">
            <input type="checkbox" v-model="forgotModal.showPwd" />
            <span>Tampilkan password</span>
          </label>

          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="forgotModal.step = 1">Kembali</button>
            <button type="submit" class="btn btn-primary" :disabled="forgotModal.loading">
              <i class="ti ti-check"></i>
              {{ forgotModal.loading ? 'Menyimpan...' : 'Simpan Password Baru' }}
            </button>
          </div>
        </form>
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
  username: '',
  password: ''
})

const showPassword = ref(false)
const isLoading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

const forgotModal = reactive({
  show: false,
  step: 1,
  identifier: '',
  reset_code: '',
  new_password: '',
  confirm_password: '',
  showPwd: false,
  loading: false,
  error: '',
  info: ''
})

const openForgotModal = () => {
  forgotModal.show = true
  forgotModal.step = 1
  forgotModal.identifier = form.username || ''
  forgotModal.reset_code = ''
  forgotModal.new_password = ''
  forgotModal.confirm_password = ''
  forgotModal.error = ''
  forgotModal.info = ''
}

const requestResetCode = async () => {
  forgotModal.loading = true
  forgotModal.error = ''
  forgotModal.info = ''
  try {
    const res = await apiFetch('/auth/forgot-password', {
      method: 'POST',
      body: { identifier: forgotModal.identifier.trim() }
    })
    forgotModal.info = res?.message || 'Kode reset 6 digit sudah dibuat.'
    forgotModal.step = 2
  } catch (err) {
    forgotModal.error = err?.data?.detail || 'Gagal membuat kode reset password.'
  } finally {
    forgotModal.loading = false
  }
}

const submitForgotReset = async () => {
  forgotModal.error = ''
  if (forgotModal.new_password !== forgotModal.confirm_password) {
    forgotModal.error = 'Konfirmasi password tidak cocok!'
    return
  }
  if (forgotModal.new_password.trim().length < 4) {
    forgotModal.error = 'Password baru minimal 4 karakter!'
    return
  }
  forgotModal.loading = true
  try {
    const res = await apiFetch('/auth/reset-password', {
      method: 'POST',
      body: {
        identifier: forgotModal.identifier.trim(),
        reset_code: forgotModal.reset_code.trim(),
        new_password: forgotModal.new_password.trim(),
        confirm_password: forgotModal.confirm_password.trim()
      }
    })
    forgotModal.show = false
    errorMessage.value = ''
    successMessage.value = res?.message || 'Password berhasil direset! Silakan login.'
  } catch (err) {
    forgotModal.error = err?.data?.detail || 'Gagal mereset password.'
  } finally {
    forgotModal.loading = false
  }
}

const handleLogin = async () => {
  isLoading.value = true
  errorMessage.value = ''
  successMessage.value = ''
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
