<template>
  <div>
    <!-- Page Header Bar -->
    <div class="page-header-bar">
      <div class="page-header-left">
        <h1 class="page-title">Manajemen RBAC (Role-Based Access Control)</h1>
      </div>
      <div class="page-header-right">
        <ul class="breadcrumb-style">
          <li class="bc-item"><a href="/" class="bc-link">Project YOU</a></li>
          <li class="bc-item bc-current">Manajemen Akses</li>
        </ul>
      </div>
    </div>

    <!-- Alert status action -->
    <div v-if="alertMessage" :class="alertSuccess ? 'bg-label-success' : 'bg-label-danger'" style="padding: 12px 16px; border-radius: 8px; margin-bottom: 20px;">
      <i :class="alertSuccess ? 'ti ti-check' : 'ti ti-alert-triangle'"></i> {{ alertMessage }}
    </div>

    <!-- Tab Navigasi -->
    <div class="nav-tabs" style="margin-bottom: 24px;">
      <button 
        class="nav-link" 
        :class="{ 'active': activeTab === 'users' }" 
        @click="activeTab = 'users'"
      >
        <i class="ti ti-users"></i> Daftar Pengguna (Users)
      </button>
      <button 
        class="nav-link" 
        :class="{ 'active': activeTab === 'matrix' }" 
        @click="activeTab = 'matrix'"
      >
        <i class="ti ti-shield"></i> Matriks Hak Akses (Role Permissions)
      </button>
    </div>

    <!-- =========================================================================
         TAB 1: DAFTAR PENGGUNA (USERS)
         ========================================================================= -->
    <div v-if="activeTab === 'users'">
      <!-- Card Tabel Pengguna -->
      <div class="card" style="margin-bottom: 24px;">
        <div class="card-header" style="display: flex; justify-content: space-between; align-items: center; padding: 16px 20px;">
          <div>
            <span style="font-weight: 700; font-size: 16px;">Pengguna Terdaftar ({{ usersList.length }})</span>
            <div style="font-size: 12px; color: var(--text-gray); margin-top: 2px;">
              Klik tombol <strong>Edit</strong> pada baris pengguna untuk mengubah nama, email, role, status, atau password.
            </div>
          </div>
          <button class="btn btn-primary" @click="openCreateModal" style="display: flex; align-items: center; gap: 6px;">
            <i class="ti ti-user-plus"></i> Tambah Pengguna Baru
          </button>
        </div>

        <div class="custom-dt-container" style="border: none; padding: 0;">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>USERNAME</th>
                <th>NAMA & EMAIL</th>
                <th>ROLE</th>
                <th>HAK AKSES AKTIF</th>
                <th>STATUS</th>
                <th style="width: 140px;">AKSI</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="u in usersList" :key="u.id">
                <td><strong>#{{ u.id }}</strong></td>
                <td>
                  <span style="font-weight: 700; color: var(--text-dark);">{{ u.username }}</span>
                </td>
                <td>
                  <div style="font-weight: 600;">{{ u.full_name || u.display_name || '-' }}</div>
                  <small style="color: var(--text-gray);">{{ u.email }}</small>
                </td>
                <td>
                  <span 
                    v-for="r in u.roles" 
                    :key="r.id" 
                    class="badge" 
                    :class="r.name === 'ADMIN' ? 'bg-label-primary' : r.name === 'OPERATOR' ? 'bg-label-info' : 'bg-label-secondary'"
                    style="margin-right: 4px;"
                  >
                    {{ r.name }}
                  </span>
                </td>
                <td>
                  <span class="badge bg-label-success">{{ u.permissions ? u.permissions.length : 0 }} Hak Akses</span>
                </td>
                <td>
                  <span :class="u.is_active ? 'badge bg-label-success' : 'badge bg-label-danger'">
                    {{ u.is_active ? 'Aktif' : 'Nonaktif' }}
                  </span>
                </td>
                <td>
                  <div style="display: flex; gap: 8px; align-items: center;">
                    <!-- Tombol Edit Pop-up -->
                    <button 
                      class="btn btn-primary" 
                      style="padding: 5px 12px; font-size: 12px; font-weight: 600; display: inline-flex; align-items: center; gap: 5px;"
                      @click="openEditModal(u)"
                      title="Edit Semua Data Pengguna"
                    >
                      <i class="ti ti-edit"></i> Edit
                    </button>

                    <!-- Tombol Hapus (Kecuali Admin) -->
                    <button 
                      v-if="u.username !== 'admin'"
                      class="btn btn-danger" 
                      style="padding: 5px 10px; font-size: 12px;"
                      @click="deleteUser(u.id)"
                      title="Hapus Pengguna"
                    >
                      <i class="ti ti-trash"></i>
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- =========================================================================
         TAB 2: MATRIKS HAK AKSES ROLE (PERMISSIONS MATRIX)
         ========================================================================= -->
    <div v-if="activeTab === 'matrix'">
      <div class="card">
        <div class="card-header">
          <span>Matriks Hak Akses (Permissions) per Role</span>
          <button class="btn btn-primary" @click="saveRolePermissions" :disabled="isSavingMatrix">
            <i class="ti ti-device-floppy"></i> Simpan Konfigurasi Role
          </button>
        </div>
        <div class="card-body">
          <p style="font-size: 13px; color: var(--text-gray); margin-top: 0;">
            Centang hak akses yang diizinkan untuk masing-masing role pengguna di sistem.
          </p>

          <div class="custom-dt-container" style="padding: 0; border: none;">
            <table>
              <thead>
                <tr>
                  <th style="width: 250px;">Modul & Hak Akses</th>
                  <th style="width: 300px;">Deskripsi Izin</th>
                  <th v-for="r in rolesList" :key="r.id" style="text-align: center;">
                    {{ r.name }}
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="p in permissionsList" :key="p.id">
                  <td>
                    <span class="badge bg-label-secondary" style="margin-right: 6px;">{{ p.module }}</span>
                    <code>{{ p.code }}</code>
                  </td>
                  <td>{{ p.description || p.name }}</td>
                  <td v-for="r in rolesList" :key="r.id" style="text-align: center;">
                    <input 
                      type="checkbox" 
                      :checked="isPermChecked(r.id, p.id)" 
                      @change="togglePerm(r.id, p.id)"
                      :disabled="r.name === 'ADMIN'"
                      style="width: 18px; height: 18px; cursor: pointer; accent-color: var(--primary);"
                    />
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- =========================================================================
         POPUP MODAL: EDIT DATA PENGGUNA (EDIT SEMUA DATA)
         ========================================================================= -->
    <div v-if="editModal.show" class="modal-backdrop" @click.self="editModal.show = false">
      <div class="modal-box" style="max-width: 580px; width: 95%;">
        <div class="modal-header">
          <h3 class="modal-title">
            <i class="ti ti-user-edit text-primary"></i> Edit Data Pengguna
          </h3>
          <button class="btn-close" @click="editModal.show = false">&times;</button>
        </div>

        <form @submit.prevent="submitEditUser" class="modal-form">
          <!-- User ID & Current Badge -->
          <div style="display: flex; align-items: center; justify-content: space-between; padding: 10px 14px; background: rgba(59, 157, 130, 0.08); border-radius: 8px; border: 1px solid rgba(59, 157, 130, 0.2); margin-bottom: 8px;">
            <div style="font-size: 13px;">
              <span style="color: var(--text-gray);">ID Pengguna:</span>
              <strong> #{{ editModal.id }}</strong>
            </div>
            <span class="badge bg-label-primary">@{{ editModal.originalUsername }}</span>
          </div>

          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px;">
            <!-- Nama Lengkap -->
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label font-semibold">Nama Lengkap</label>
              <input 
                type="text" 
                v-model="editModal.full_name" 
                class="form-control" 
                placeholder="Contoh: Ardianto" 
                required 
              />
            </div>

            <!-- Username -->
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label font-semibold">Username</label>
              <input 
                type="text" 
                v-model="editModal.username" 
                class="form-control" 
                placeholder="Contoh: studio_master" 
                required 
              />
            </div>

            <!-- Email -->
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label font-semibold">Email</label>
              <input 
                type="email" 
                v-model="editModal.email" 
                class="form-control" 
                placeholder="user@teras.studio" 
                required 
              />
            </div>

            <!-- Role Akses -->
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label font-semibold">Role Akses</label>
              <select v-model="editModal.role_id" class="form-select" required>
                <option v-for="r in rolesList" :key="r.id" :value="r.id">
                  {{ r.name }} - {{ r.description }}
                </option>
              </select>
            </div>
          </div>

          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 6px;">
            <!-- Status Akun -->
            <div class="form-group" style="margin-bottom: 0; grid-column: 1 / -1;">
              <label class="form-label font-semibold">Status Akun</label>
              <select v-model="editModal.is_active" class="form-select">
                <option :value="true">🟢 Aktif (Dapat Login)</option>
                <option :value="false">🔴 Nonaktif (Dibekukan)</option>
              </select>
            </div>

            <!-- Password Baru -->
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label font-semibold">
                Ganti Password <span style="font-size: 11px; font-weight: normal; color: var(--text-gray);">(Opsional)</span>
              </label>
              <input 
                type="password" 
                v-model="editModal.password" 
                class="form-control" 
                placeholder="Kosongkan jika tidak diubah" 
              />
            </div>

            <!-- Konfirmasi Password Baru -->
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label font-semibold">Konfirmasi Password</label>
              <input 
                type="password" 
                v-model="editModal.confirm_password" 
                class="form-control" 
                placeholder="Ulangi password baru" 
                :disabled="!editModal.password"
              />
              <small
                v-if="editModal.password && editModal.confirm_password && editModal.password !== editModal.confirm_password"
                class="text-danger"
                style="display: block; margin-top: 4px; font-size: 11px;"
              >
                Konfirmasi password tidak cocok!
              </small>
            </div>
          </div>
          <small style="color: var(--text-gray); font-size: 11px; margin-top: 2px;">
            💡 <em>Biarkan kolom password kosong jika Anda tidak ingin mengubah password akun ini.</em>
          </small>

          <div class="modal-footer" style="margin-top: 16px;">
            <button type="button" class="btn btn-secondary" @click="editModal.show = false">
              Batal
            </button>
            <button type="submit" class="btn btn-primary" :disabled="editModal.loading">
              <i class="ti ti-device-floppy"></i>
              {{ editModal.loading ? 'Menyimpan...' : 'Simpan Semua Perubahan' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- =========================================================================
         POPUP MODAL: TAMBAH PENGGUNA BARU
         ========================================================================= -->
    <div v-if="createModal.show" class="modal-backdrop" @click.self="createModal.show = false">
      <div class="modal-box" style="max-width: 540px; width: 95%;">
        <div class="modal-header">
          <h3 class="modal-title">
            <i class="ti ti-user-plus text-primary"></i> Tambah Pengguna Baru
          </h3>
          <button class="btn-close" @click="createModal.show = false">&times;</button>
        </div>

        <form @submit.prevent="submitCreateUser" class="modal-form">
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px;">
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label font-semibold">Username</label>
              <input type="text" v-model="createModal.username" class="form-control" placeholder="e.g. editor1" required />
            </div>

            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label font-semibold">Email</label>
              <input type="email" v-model="createModal.email" class="form-control" placeholder="user@domain.com" required />
            </div>

            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label font-semibold">Nama Lengkap</label>
              <input type="text" v-model="createModal.full_name" class="form-control" placeholder="Nama Lengkap" />
            </div>

            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label font-semibold">Role Akses</label>
              <select v-model="createModal.role_id" class="form-select" required>
                <option v-for="r in rolesList" :key="r.id" :value="r.id">{{ r.name }}</option>
              </select>
            </div>
          </div>

          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 6px;">
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label font-semibold">Password Akun</label>
              <input type="password" v-model="createModal.password" class="form-control" placeholder="Minimal 4 karakter" required />
            </div>

            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label font-semibold">Konfirmasi Password</label>
              <input type="password" v-model="createModal.confirm_password" class="form-control" placeholder="Ulangi password" required />
              <small
                v-if="createModal.confirm_password && createModal.password !== createModal.confirm_password"
                class="text-danger"
                style="display: block; margin-top: 4px; font-size: 11px;"
              >
                Konfirmasi password tidak cocok!
              </small>
            </div>
          </div>

          <div class="modal-footer" style="margin-top: 16px;">
            <button type="button" class="btn btn-secondary" @click="createModal.show = false">
              Batal
            </button>
            <button type="submit" class="btn btn-primary" :disabled="createModal.loading">
              <i class="ti ti-plus"></i>
              {{ createModal.loading ? 'Menyimpan...' : 'Simpan Pengguna' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
const { apiFetch } = useApi()
const { user: currentUser, token: currentToken, setAuth } = useAuth()
const { showSuccess, showError, showConfirm } = useAlertPopup()

const activeTab = ref('users')
const usersList = ref([])
const rolesList = ref([])
const permissionsList = ref([])

const alertMessage = ref('')
const alertSuccess = ref(true)
const isSavingMatrix = ref(false)

// Struktur lokal matriks hak akses: { [roleId: number]: Set<number> }
const matrixState = ref({})

// State Popup Modal Edit Pengguna (Edit Semua Data)
const editModal = reactive({
  show: false,
  id: null,
  originalUsername: '',
  username: '',
  full_name: '',
  email: '',
  role_id: null,
  is_active: true,
  password: '',
  confirm_password: '',
  loading: false
})

// State Popup Modal Tambah Pengguna
const createModal = reactive({
  show: false,
  username: '',
  email: '',
  full_name: '',
  password: '',
  confirm_password: '',
  role_id: null,
  loading: false
})

const showAlert = (msg, success = true) => {
  if (success) {
    showSuccess(msg, 'Operasi Berhasil')
  } else {
    showError(msg, 'Terjadi Kesalahan')
  }
}

const loadData = async () => {
  try {
    const [users, roles, perms] = await Promise.all([
      apiFetch('/rbac/users'),
      apiFetch('/rbac/roles'),
      apiFetch('/rbac/permissions')
    ])

    usersList.value = users
    rolesList.value = roles
    permissionsList.value = perms

    if (roles.length > 0 && !createModal.role_id) {
      createModal.role_id = roles[0].id
    }

    // Inisialisasi matrix state
    const m = {}
    for (const r of roles) {
      m[r.id] = new Set(r.permissions.map(p => p.id))
    }
    matrixState.value = m
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal memuat data RBAC', false)
  }
}

// Buka Modal Edit Pengguna (Isi semua data saat ini ke form)
const openEditModal = (u) => {
  editModal.id = u.id
  editModal.originalUsername = u.username
  editModal.username = u.username
  editModal.full_name = u.full_name || u.display_name || ''
  editModal.email = u.email || ''
  // Cari role_id pengguna saat ini
  if (u.roles && u.roles.length > 0) {
    editModal.role_id = u.roles[0].id
  } else if (rolesList.value.length > 0) {
    editModal.role_id = rolesList.value[0].id
  }
  editModal.is_active = u.is_active !== undefined ? u.is_active : true
  editModal.password = ''
  editModal.confirm_password = ''
  editModal.loading = false
  editModal.show = true
}

// Submit Edit Semua Data Pengguna
const submitEditUser = async () => {
  if (editModal.password && editModal.password.trim().length < 4) {
    showAlert('Password baru minimal 4 karakter!', false)
    return
  }
  if (editModal.password && editModal.password.trim() !== (editModal.confirm_password || '').trim()) {
    showAlert('Konfirmasi password tidak cocok!', false)
    return
  }

  editModal.loading = true
  try {
    const payload = {
      username: editModal.username,
      full_name: editModal.full_name,
      email: editModal.email,
      role_id: editModal.role_id,
      is_active: editModal.is_active
    }
    if (editModal.password && editModal.password.trim()) {
      payload.password = editModal.password.trim()
      payload.confirm_password = (editModal.confirm_password || '').trim()
    }

    const res = await apiFetch(`/rbac/users/${editModal.id}`, {
      method: 'PUT',
      body: payload
    })

    // Jika akun yang sedang login ikut diubah (username / nama), perbarui cache lokal agar Topbar langsung sesuai
    if (currentUser.value && currentUser.value.id === editModal.id && currentToken.value && res?.user) {
      setAuth(currentToken.value, {
        ...currentUser.value,
        username: res.user.username,
        email: res.user.email,
        full_name: res.user.full_name,
        roles: res.user.roles || currentUser.value.roles
      })
    }

    showAlert(res?.message || 'Data pengguna berhasil diperbarui!')
    editModal.show = false
    await loadData()
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal memperbarui data pengguna', false)
  } finally {
    editModal.loading = false
  }
}

// Buka Modal Tambah Pengguna
const openCreateModal = () => {
  createModal.username = ''
  createModal.email = ''
  createModal.full_name = ''
  createModal.password = ''
  createModal.confirm_password = ''
  if (rolesList.value.length > 0) {
    createModal.role_id = rolesList.value[0].id
  }
  createModal.loading = false
  createModal.show = true
}

// Submit Tambah Pengguna Baru
const submitCreateUser = async () => {
  if (createModal.password !== createModal.confirm_password) {
    showAlert('Konfirmasi password tidak cocok!', false)
    return
  }
  if (createModal.password.length < 4) {
    showAlert('Password minimal 4 karakter!', false)
    return
  }
  createModal.loading = true
  try {
    await apiFetch('/rbac/users', {
      method: 'POST',
      body: {
        username: createModal.username,
        email: createModal.email,
        full_name: createModal.full_name,
        password: createModal.password,
        confirm_password: createModal.confirm_password,
        role_ids: [createModal.role_id]
      }
    })
    showAlert('Pengguna baru berhasil ditambahkan!')
    createModal.show = false
    await loadData()
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal membuat pengguna', false)
  } finally {
    createModal.loading = false
  }
}

const deleteUser = async (userId) => {
  const confirmed = await showConfirm('Apakah Anda yakin ingin menghapus pengguna ini?', {
    title: 'Hapus Pengguna',
    type: 'error',
    confirmText: 'Ya, Hapus'
  })
  if (!confirmed) return

  try {
    await apiFetch(`/rbac/users/${userId}`, { method: 'DELETE' })
    showAlert('Pengguna berhasil dihapus!')
    await loadData()
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal menghapus pengguna', false)
  }
}

const isPermChecked = (roleId, permId) => {
  return matrixState.value[roleId]?.has(permId) || false
}

const togglePerm = (roleId, permId) => {
  if (!matrixState.value[roleId]) {
    matrixState.value[roleId] = new Set()
  }
  if (matrixState.value[roleId].has(permId)) {
    matrixState.value[roleId].delete(permId)
  } else {
    matrixState.value[roleId].add(permId)
  }
}

const saveRolePermissions = async () => {
  isSavingMatrix.value = true
  try {
    for (const role of rolesList.value) {
      if (role.name === 'ADMIN') continue // Admin selalu full akses
      const pids = Array.from(matrixState.value[role.id] || [])
      await apiFetch(`/rbac/roles/${role.id}/permissions`, {
        method: 'PUT',
        body: { permission_ids: pids }
      })
    }
    showAlert('Matriks hak akses role berhasil disimpan!')
    await loadData()
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal menyimpan hak akses', false)
  } finally {
    isSavingMatrix.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>
