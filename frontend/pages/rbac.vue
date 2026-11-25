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

    <!-- Tab Navigasi (Defensive Guards Style Standard) -->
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
      <!-- Form Tambah User Baru -->
      <div class="card" style="margin-bottom: 24px;">
        <div class="card-header">
          <span>+ Tambah Pengguna Baru</span>
        </div>
        <div class="card-body">
          <form @submit.prevent="createUser" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; align-items: end;">
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label">Username</label>
              <input type="text" v-model="newUser.username" class="form-control" placeholder="e.g. editor1" required />
            </div>

            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label">Email</label>
              <input type="email" v-model="newUser.email" class="form-control" placeholder="user@domain.com" required />
            </div>

            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label">Nama Lengkap</label>
              <input type="text" v-model="newUser.full_name" class="form-control" placeholder="Nama Lengkap" />
            </div>

            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label">Password</label>
              <input type="password" v-model="newUser.password" class="form-control" placeholder="Minimal 6 karakter" required />
            </div>

            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label">Role Akses</label>
              <select v-model="newUser.role_id" class="form-select" required>
                <option v-for="r in rolesList" :key="r.id" :value="r.id">{{ r.name }}</option>
              </select>
            </div>

            <button type="submit" class="btn btn-primary" :disabled="isSavingUser">
              <i class="ti ti-plus"></i> Simpan Pengguna
            </button>
          </form>
        </div>
      </div>

      <!-- Tabel Data Pengguna -->
      <div class="custom-dt-container">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Username</th>
              <th>Nama & Email</th>
              <th>Role</th>
              <th>Hak Akses Aktif</th>
              <th>Status</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="u in usersList" :key="u.id">
              <td>#{{ u.id }}</td>
              <td><strong>{{ u.username }}</strong></td>
              <td>
                <div>{{ u.full_name || '-' }}</div>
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
                <span class="badge bg-label-success">{{ u.permissions.length }} Hak Akses</span>
              </td>
              <td>
                <span :class="u.is_active ? 'badge bg-label-success' : 'badge bg-label-danger'">
                  {{ u.is_active ? 'Aktif' : 'Nonaktif' }}
                </span>
              </td>
              <td>
                <div style="display: flex; gap: 6px;">
                  <button 
                    class="btn btn-secondary" 
                    style="padding: 4px 8px; font-size: 11px;"
                    @click="toggleUserStatus(u.id)"
                    title="Ubah Status Aktif/Nonaktif"
                  >
                    <i class="ti ti-power"></i>
                  </button>
                  <button 
                    v-if="u.username !== 'admin'"
                    class="btn btn-danger" 
                    style="padding: 4px 8px; font-size: 11px;"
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
  </div>
</template>

<script setup>
const { apiFetch } = useApi()
const { showSuccess, showError, showConfirm } = useAlertPopup()

const activeTab = ref('users')
const usersList = ref([])
const rolesList = ref([])
const permissionsList = ref([])

const alertMessage = ref('')
const alertSuccess = ref(true)

const isSavingUser = ref(false)
const isSavingMatrix = ref(false)

const newUser = reactive({
  username: '',
  email: '',
  full_name: '',
  password: '',
  role_id: 2
})

// Struktur lokal matriks hak akses: { [roleId: number]: Set<number> }
const matrixState = ref({})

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

    if (roles.length > 0 && !newUser.role_id) {
      newUser.role_id = roles[0].id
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

const createUser = async () => {
  isSavingUser.value = true
  try {
    await apiFetch('/rbac/users', {
      method: 'POST',
      body: {
        username: newUser.username,
        email: newUser.email,
        full_name: newUser.full_name,
        password: newUser.password,
        role_ids: [newUser.role_id]
      }
    })
    showAlert('Pengguna baru berhasil ditambahkan!')
    newUser.username = ''
    newUser.email = ''
    newUser.full_name = ''
    newUser.password = ''
    await loadData()
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal membuat pengguna', false)
  } finally {
    isSavingUser.value = false
  }
}

const toggleUserStatus = async (userId) => {
  try {
    await apiFetch(`/rbac/users/${userId}/toggle-status`, { method: 'PUT' })
    showAlert('Status pengguna berhasil diubah!')
    await loadData()
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal mengubah status pengguna', false)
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
