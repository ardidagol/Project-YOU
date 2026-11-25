<template>
  <div>
    <!-- Page Header Bar -->
    <div class="page-header-bar">
      <div class="page-header-left">
        <h1 class="page-title">Home Network & Device Monitor</h1>
        <p class="text-muted" style="margin: 4px 0 0 0; font-size: 0.85rem;">
          Pemantauan latensi riil, gateway router, dan daftar perangkat terhubung di jaringan studio.
        </p>
      </div>
      <div class="page-header-right" style="display: flex; gap: 8px; flex-wrap: wrap; align-items: center;">
        <button class="btn btn-secondary" style="font-size: 13px;" @click="openAddModal">
          <i class="ti ti-plus"></i> Tambah Perangkat
        </button>
        <button class="btn btn-secondary" style="font-size: 13px;" @click="runNetworkScan(false)" :disabled="isScanning">
          <i class="ti ti-refresh" :class="{ 'ti-spin': isScanning && !isSubnetSweep }"></i> 
          {{ isScanning && !isSubnetSweep ? 'Menyegarkan...' : 'Ping Semua Perangkat' }}
        </button>
        <button class="btn btn-primary" style="font-size: 13px;" @click="runNetworkScan(true)" :disabled="isScanning">
          <i class="ti ti-radar" :class="{ 'ti-spin': isScanning && isSubnetSweep }"></i>
          {{ isScanning && isSubnetSweep ? 'Memindai Subnet...' : 'Pindai Subnet (Auto-Detect)' }}
        </button>
      </div>
    </div>

    <!-- 4 Metrik Kartu Performa Jaringan Riil -->
    <div class="network-grid-cards">
      <!-- WAN Internet Status -->
      <div class="net-card">
        <div class="net-card-top">
          <div class="net-card-icon" style="background: rgba(16, 185, 129, 0.12); color: #10b981;">
            <i class="ti ti-world"></i>
          </div>
          <span class="net-card-badge" :style="stats?.wan_online ? 'background: rgba(16, 185, 129, 0.15); color: #10b981;' : 'background: rgba(239, 68, 68, 0.15); color: #ef4444;'">
            {{ stats?.wan_online ? 'TERHUBUNG' : 'TERPUTUS' }}
          </span>
        </div>
        <div class="net-card-label">Koneksi Internet (WAN)</div>
        <div class="net-card-val">
          <span class="pulse-dot" :class="stats?.wan_online ? 'online' : 'offline'"></span>
          {{ stats?.wan_latency_ms || 0 }} <span class="net-card-unit">ms</span>
        </div>
        <div class="net-card-sub">
          <i class="ti ti-cloud-check"></i> Uji via Google DNS (8.8.8.8)
        </div>
      </div>

      <!-- Local Gateway Router -->
      <div class="net-card">
        <div class="net-card-top">
          <div class="net-card-icon" style="background: rgba(59, 130, 246, 0.12); color: #3b82f6;">
            <i class="ti ti-router"></i>
          </div>
          <span class="net-card-badge" :style="stats?.gateway_online ? 'background: rgba(59, 130, 246, 0.15); color: #3b82f6;' : 'background: rgba(239, 68, 68, 0.15); color: #ef4444;'">
            {{ stats?.gateway_online ? 'ONLINE' : 'OFFLINE' }}
          </span>
        </div>
        <div class="net-card-label">Main Gateway Router</div>
        <div class="net-card-val">
          <span class="pulse-dot" :class="stats?.gateway_online ? 'online' : 'offline'"></span>
          {{ stats?.gateway_latency_ms || 0 }} <span class="net-card-unit">ms</span>
        </div>
        <div class="net-card-sub">
          <i class="ti ti-access-point"></i> IP Gateway: 192.168.1.1
        </div>
      </div>

      <!-- Average Studio Latency -->
      <div class="net-card">
        <div class="net-card-top">
          <div class="net-card-icon" style="background: rgba(245, 158, 11, 0.12); color: #f59e0b;">
            <i class="ti ti-activity"></i>
          </div>
          <span class="net-card-badge" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b;">
            RIIL
          </span>
        </div>
        <div class="net-card-label">Latensi Rata-Rata Studio</div>
        <div class="net-card-val">
          {{ stats?.avg_latency_ms || 0 }} <span class="net-card-unit">ms</span>
        </div>
        <div class="net-card-sub">
          <i class="ti ti-info-circle"></i> Dihitung dari {{ stats?.online_devices || 0 }} perangkat online
        </div>
      </div>

      <!-- Active Devices -->
      <div class="net-card">
        <div class="net-card-top">
          <div class="net-card-icon" style="background: rgba(99, 102, 241, 0.12); color: var(--primary);">
            <i class="ti ti-devices"></i>
          </div>
          <span class="net-card-badge" style="background: rgba(99, 102, 241, 0.15); color: var(--primary);">
            TOTAL: {{ stats?.total_devices || 0 }}
          </span>
        </div>
        <div class="net-card-label">Perangkat Aktif (Online)</div>
        <div class="net-card-val">
          <span class="pulse-dot online"></span>
          {{ stats?.online_devices || 0 }} <span class="net-card-unit">/ {{ stats?.total_devices || 0 }}</span>
        </div>
        <div class="net-card-sub">
          <i class="ti ti-alert-circle"></i> {{ stats?.offline_devices || 0 }} perangkat tidak merespons
        </div>
      </div>
    </div>

    <!-- Quick Ping Tester -->
    <div class="net-ping-box">
      <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; margin-bottom: 12px;">
        <div style="display: flex; align-items: center; gap: 8px;">
          <i class="ti ti-prompt" style="color: var(--primary); font-size: 1.25rem;"></i>
          <strong>Uji Latensi Ping Cepat (Host / IP / Domain)</strong>
        </div>
        <small class="text-muted">Mengirim 1 paket ICMP riil ke target</small>
      </div>
      
      <form @submit.prevent="runPingTest" style="display: flex; gap: 10px; flex-wrap: wrap;">
        <div style="flex: 1; min-width: 240px;">
          <input 
            type="text" 
            v-model="pingHost" 
            class="net-form-control" 
            placeholder="Contoh: 8.8.8.8, 192.168.1.1, atau google.com" 
            required 
          />
        </div>
        <button type="submit" class="btn btn-primary" :disabled="isPinging" style="white-space: nowrap;">
          <i class="ti" :class="isPinging ? 'ti-loader ti-spin' : 'ti-send'"></i> 
          {{ isPinging ? 'Menguji...' : 'Kirim Ping' }}
        </button>
      </form>

      <!-- Ping Result Preview inside the card -->
      <div v-if="pingResult" style="margin-top: 12px; padding: 10px 14px; background: var(--card-bg); border-radius: 8px; border: 1px solid var(--border-color); display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px;">
        <div style="display: flex; align-items: center; gap: 12px;">
          <span>Target: <strong>{{ pingResult.host }}</strong></span>
          <span :class="pingResult.is_online ? 'badge bg-label-success' : 'badge bg-label-danger'">
            {{ pingResult.is_online ? 'ONLINE' : 'OFFLINE (RTO)' }}
          </span>
        </div>
        <div>
          Waktu Respon: <strong :style="pingResult.is_online ? 'color: #10b981;' : 'color: #ef4444;'">{{ pingResult.is_online ? `${pingResult.latency_ms} ms` : 'Tidak Terjangkau' }}</strong>
        </div>
      </div>
    </div>

    <!-- Main Table Card -->
    <div class="card">
      <div class="card-header" style="padding: 1.25rem 1.5rem;">
        <div class="net-toolbar" style="margin-bottom: 0; width: 100%;">
          <div style="display: flex; align-items: center; gap: 12px; flex-wrap: wrap;">
            <div style="display: flex; align-items: center; gap: 8px;">
              <i class="ti ti-list" style="color: var(--primary); font-size: 1.25rem;"></i>
              <strong style="font-size: 1rem;">Daftar Perangkat Jaringan Studio</strong>
            </div>

            <!-- Filter Tabs -->
            <div class="net-filter-tabs">
              <button 
                class="net-tab-btn" 
                :class="{ active: filterTab === 'all' }" 
                @click="filterTab = 'all'"
              >
                Semua ({{ stats?.total_devices || 0 }})
              </button>
              <button 
                class="net-tab-btn" 
                :class="{ active: filterTab === 'online' }" 
                @click="filterTab = 'online'"
              >
                Online ({{ stats?.online_devices || 0 }})
              </button>
              <button 
                class="net-tab-btn" 
                :class="{ active: filterTab === 'offline' }" 
                @click="filterTab = 'offline'"
              >
                Offline ({{ stats?.offline_devices || 0 }})
              </button>
            </div>
          </div>

          <!-- Search Input -->
          <div style="display: flex; align-items: center; gap: 8px;">
            <div style="position: relative;">
              <input 
                type="text" 
                v-model="searchQuery" 
                placeholder="Cari nama, IP, tipe..." 
                class="net-form-control net-search-input"
              />
            </div>
          </div>
        </div>
      </div>

      <div class="card-body" style="padding: 0;">
        <div class="net-table-container">
          <table class="net-table">
            <thead>
              <tr>
                <th style="width: 110px;">Status</th>
                <th>Nama Perangkat (Hostname)</th>
                <th>Alamat IP</th>
                <th>MAC Address</th>
                <th>Tipe Perangkat</th>
                <th>Latensi</th>
                <th>Terakhir Diperiksa</th>
                <th style="text-align: right; width: 140px;">Aksi</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="filteredDevices.length === 0">
                <td colspan="8" style="text-align: center; padding: 2.5rem; color: var(--text-gray);">
                  <i class="ti ti-devices-off" style="font-size: 2rem; display: block; margin-bottom: 8px; opacity: 0.5;"></i>
                  Tidak ada perangkat yang sesuai dengan filter.
                </td>
              </tr>
              <tr v-for="dev in filteredDevices" :key="dev.id">
                <td>
                  <div style="display: flex; align-items: center; gap: 6px;">
                    <span class="pulse-dot" :class="dev.is_online ? 'online' : 'offline'"></span>
                    <span :class="dev.is_online ? 'badge bg-label-success' : 'badge bg-label-danger'">
                      {{ dev.is_online ? 'ONLINE' : 'OFFLINE' }}
                    </span>
                  </div>
                </td>
                <td>
                  <div class="net-dev-info">
                    <div class="net-dev-icon">
                      <i :class="getDeviceIcon(dev.device_type)"></i>
                    </div>
                    <div>
                      <span class="net-dev-name">{{ dev.hostname || 'Tanpa Nama' }}</span>
                      <span class="net-dev-vendor">{{ dev.vendor || 'Generic Device' }}</span>
                    </div>
                  </div>
                </td>
                <td>
                  <span class="net-ip-tag">{{ dev.ip_address }}</span>
                </td>
                <td>
                  <span class="net-mac-tag">{{ dev.mac_address || '-' }}</span>
                </td>
                <td>
                  <span 
                    class="badge"
                    :class="getTypeBadgeClass(dev.device_type)"
                  >
                    {{ (dev.device_type || 'OTHER').toUpperCase() }}
                  </span>
                </td>
                <td>
                  <div class="net-latency" :class="getLatencyClass(dev.is_online, dev.latency_ms)">
                    <i class="ti" :class="dev.is_online ? 'ti-bolt' : 'ti-circle-x'"></i>
                    <span>{{ dev.is_online ? `${dev.latency_ms} ms` : '-' }}</span>
                  </div>
                </td>
                <td style="font-size: 12px; color: var(--text-gray);">
                  {{ dev.last_seen || '-' }}
                </td>
                <td>
                  <div class="net-action-btns" style="justify-content: flex-end;">
                    <button 
                      class="btn-icon-sm btn-ping" 
                      title="Ping Perangkat Ini" 
                      :disabled="pingingDeviceId === dev.id"
                      @click="pingDevice(dev)"
                    >
                      <i class="ti" :class="pingingDeviceId === dev.id ? 'ti-loader ti-spin' : 'ti-activity'"></i>
                    </button>
                    <button 
                      class="btn-icon-sm" 
                      title="Edit Perangkat" 
                      @click="openEditModal(dev)"
                    >
                      <i class="ti ti-edit"></i>
                    </button>
                    <button 
                      class="btn-icon-sm btn-del" 
                      title="Hapus Perangkat" 
                      @click="openDeleteConfirm(dev)"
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

    <!-- Modal Tambah / Edit Perangkat -->
    <div v-if="showModal" class="net-modal-backdrop" @click.self="showModal = false">
      <div class="net-modal-content">
        <div class="net-modal-header">
          <h3 class="net-modal-title">
            <i class="ti" :class="isEditing ? 'ti-edit' : 'ti-plus'"></i>
            {{ isEditing ? 'Edit Perangkat Jaringan' : 'Tambah Perangkat Baru' }}
          </h3>
          <button class="btn-icon-sm" @click="showModal = false">
            <i class="ti ti-x"></i>
          </button>
        </div>
        <form @submit.prevent="saveDevice">
          <div class="net-modal-body">
            <div class="net-form-group">
              <label class="net-form-label">Nama Perangkat / Hostname *</label>
              <input 
                type="text" 
                v-model="deviceForm.hostname" 
                class="net-form-control" 
                placeholder="Contoh: CCTV Depan Rumah, Workstation PC" 
                required 
              />
            </div>

            <div class="net-form-group">
              <label class="net-form-label">Alamat IP (IPv4) *</label>
              <input 
                type="text" 
                v-model="deviceForm.ip_address" 
                class="net-form-control" 
                placeholder="Contoh: 192.168.1.20" 
                required 
              />
            </div>

            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
              <div class="net-form-group">
                <label class="net-form-label">Tipe Perangkat</label>
                <select v-model="deviceForm.device_type" class="net-form-control">
                  <option value="router">Router / Gateway</option>
                  <option value="pc">PC / Workstation</option>
                  <option value="phone">Smartphone / Tablet</option>
                  <option value="cctv">CCTV / IP Camera</option>
                  <option value="iot">Smart TV / IoT</option>
                  <option value="other">Lainnya (DNS/Server)</option>
                </select>
              </div>

              <div class="net-form-group">
                <label class="net-form-label">Vendor Perangkat</label>
                <input 
                  type="text" 
                  v-model="deviceForm.vendor" 
                  class="net-form-control" 
                  placeholder="Contoh: Hikvision, Apple, ASUS" 
                />
              </div>
            </div>

            <div class="net-form-group" style="margin-bottom: 0;">
              <label class="net-form-label">MAC Address (Opsional)</label>
              <input 
                type="text" 
                v-model="deviceForm.mac_address" 
                class="net-form-control" 
                placeholder="Contoh: 00:1A:2B:3C:4D:5E" 
              />
            </div>
          </div>
          <div class="net-modal-footer">
            <button type="button" class="btn btn-secondary" @click="showModal = false">
              Batal
            </button>
            <button type="submit" class="btn btn-primary" :disabled="isSaving">
              <i class="ti ti-device-floppy"></i> {{ isSaving ? 'Menyimpan...' : 'Simpan Perangkat' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- ===================================================================== -->
    <!-- POPUP MODAL NOTIFIKASI ELEGAN (Pengganti Alert Web Standar)          -->
    <!-- ===================================================================== -->
    <div v-if="popupModal.show" class="popup-modal-backdrop" @click.self="closePopupModal">
      <div class="popup-modal-dialog">
        <div class="popup-modal-icon-wrapper" :class="popupModal.type">
          <i :class="popupModalIcon"></i>
        </div>
        <h4 class="popup-modal-title">{{ popupModal.title }}</h4>
        <p class="popup-modal-desc">{{ popupModal.message }}</p>
        <div class="popup-modal-actions">
          <button class="popup-modal-btn btn-primary" @click="closePopupModal">
            Mengerti
          </button>
        </div>
      </div>
    </div>

    <!-- ===================================================================== -->
    <!-- POPUP MODAL KONFIRMASI HAPUS PERANGKAT (Pengganti confirm() browser) -->
    <!-- ===================================================================== -->
    <div v-if="confirmModal.show" class="popup-modal-backdrop" @click.self="confirmModal.show = false">
      <div class="popup-modal-dialog">
        <div class="popup-modal-icon-wrapper error">
          <i class="ti ti-trash"></i>
        </div>
        <h4 class="popup-modal-title">Hapus Perangkat Jaringan?</h4>
        <p class="popup-modal-desc">
          Apakah Anda yakin ingin menghapus perangkat <br/>
          <strong>"{{ confirmModal.device?.hostname }}"</strong> (<code>{{ confirmModal.device?.ip_address }}</code>)<br/>
          dari daftar pantauan jaringan studio?
        </p>
        <div class="popup-modal-actions">
          <button class="popup-modal-btn btn-secondary" @click="confirmModal.show = false">
            Batal
          </button>
          <button class="popup-modal-btn btn-danger" :disabled="isDeleting" @click="executeDeleteDevice">
            <i class="ti" :class="isDeleting ? 'ti-loader ti-spin' : 'ti-trash'"></i>
            {{ isDeleting ? 'Menghapus...' : 'Ya, Hapus' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const { apiFetch } = useApi()

// State
const stats = ref(null)
const filterTab = ref('all')
const searchQuery = ref('')
const pingHost = ref('192.168.1.1')
const pingResult = ref(null)
const isPinging = ref(false)
const isScanning = ref(false)
const isSubnetSweep = ref(false)
const pingingDeviceId = ref(null)

// =========================================================================
// POPUP MODAL NOTIFICATION SYSTEM
// =========================================================================
const popupModal = reactive({
  show: false,
  type: 'success', // 'success', 'error', 'warning', 'info'
  title: 'Berhasil',
  message: ''
})

const popupModalIcon = computed(() => {
  switch (popupModal.type) {
    case 'success': return 'ti ti-circle-check'
    case 'error': return 'ti ti-alert-triangle'
    case 'warning': return 'ti ti-alert-circle'
    case 'info': return 'ti ti-info-circle'
    default: return 'ti ti-bell'
  }
})

const showPopup = (msg, type = 'success', title = null) => {
  popupModal.message = msg
  popupModal.type = type
  popupModal.title = title || (
    type === 'success' ? 'Operasi Berhasil' : 
    type === 'error' ? 'Terjadi Kesalahan' : 
    type === 'warning' ? 'Perhatian' : 'Pemberitahuan'
  )
  popupModal.show = true
}

const closePopupModal = () => {
  popupModal.show = false
}

// =========================================================================
// DELETE CONFIRMATION MODAL SYSTEM
// =========================================================================
const confirmModal = reactive({
  show: false,
  device: null
})
const isDeleting = ref(false)

const openDeleteConfirm = (dev) => {
  confirmModal.device = dev
  confirmModal.show = true
}

const executeDeleteDevice = async () => {
  if (!confirmModal.device) return
  isDeleting.value = true
  const devName = confirmModal.device.hostname || confirmModal.device.ip_address
  try {
    await apiFetch(`/network/devices/${confirmModal.device.id}`, { method: 'DELETE' })
    confirmModal.show = false
    showPopup(`Perangkat "${devName}" berhasil dihapus dari pemantauan jaringan.`, 'success', 'Perangkat Dihapus')
    await loadStats()
  } catch (err) {
    showPopup(err?.data?.detail || 'Gagal menghapus perangkat dari sistem.', 'error', 'Gagal Hapus')
  } finally {
    isDeleting.value = false
  }
}

// =========================================================================
// ADD / EDIT DEVICE MODAL
// =========================================================================
const showModal = ref(false)
const isEditing = ref(false)
const editingId = ref(null)
const isSaving = ref(false)

const deviceForm = reactive({
  hostname: '',
  ip_address: '',
  device_type: 'other',
  vendor: '',
  mac_address: ''
})

// Filtered Devices
const filteredDevices = computed(() => {
  let list = stats.value?.devices || []

  if (filterTab.value === 'online') {
    list = list.filter(d => d.is_online)
  } else if (filterTab.value === 'offline') {
    list = list.filter(d => !d.is_online)
  }

  if (searchQuery.value.trim()) {
    const q = searchQuery.value.toLowerCase().trim()
    list = list.filter(d => 
      (d.hostname && d.hostname.toLowerCase().includes(q)) ||
      (d.ip_address && d.ip_address.toLowerCase().includes(q)) ||
      (d.vendor && d.vendor.toLowerCase().includes(q)) ||
      (d.device_type && d.device_type.toLowerCase().includes(q)) ||
      (d.mac_address && d.mac_address.toLowerCase().includes(q))
    )
  }

  return list
})

// Load Stats
const loadStats = async () => {
  try {
    const res = await apiFetch('/network/stats')
    stats.value = res
  } catch (err) {
    console.error('Failed to load network stats:', err)
  }
}

// Ping Arbitrary Host
const runPingTest = async () => {
  if (!pingHost.value.trim()) return
  isPinging.value = true
  pingResult.value = null
  try {
    const res = await apiFetch('/network/ping', {
      method: 'POST',
      body: { host: pingHost.value.trim() }
    })
    pingResult.value = res
    if (res.is_online) {
      showPopup(`Target ${res.host} merespons dengan latensi ${res.latency_ms} ms.`, 'success', 'Ping Berhasil (Online)')
    } else {
      showPopup(`Target ${res.host} tidak merespons (Request Timed Out).`, 'error', 'Ping Gagal (Offline)')
    }
  } catch (err) {
    showPopup(err?.data?.detail || 'Gagal mengirim ping ke target host.', 'error', 'Gagal Uji Ping')
  } finally {
    isPinging.value = false
  }
}

// Ping Single Device in Table
const pingDevice = async (dev) => {
  pingingDeviceId.value = dev.id
  try {
    const updated = await apiFetch(`/network/devices/${dev.id}/ping`, { method: 'POST' })
    if (stats.value?.devices) {
      const idx = stats.value.devices.findIndex(d => d.id === dev.id)
      if (idx !== -1) {
        stats.value.devices[idx].is_online = updated.is_online
        stats.value.devices[idx].latency_ms = updated.latency_ms
        stats.value.devices[idx].last_seen = updated.last_seen
      }
    }
    // Refresh stats summary
    await loadStats()
    if (updated.is_online) {
      showPopup(`Perangkat "${updated.hostname}" (${updated.ip_address}) ONLINE dengan latensi ${updated.latency_ms} ms.`, 'success', 'Hasil Ping Perangkat')
    } else {
      showPopup(`Perangkat "${updated.hostname}" (${updated.ip_address}) OFFLINE / Tidak merespons paket ICMP.`, 'error', 'Perangkat Offline')
    }
  } catch (err) {
    showPopup(err?.data?.detail || 'Gagal melakukan ping ke perangkat.', 'error', 'Gagal Ping')
  } finally {
    pingingDeviceId.value = null
  }
}

// Run Network Scan or Subnet Sweep
const runNetworkScan = async (sweep = false) => {
  isScanning.value = true
  isSubnetSweep.value = sweep
  try {
    const res = await apiFetch('/network/scan', {
      method: 'POST',
      body: { sweep_subnet: sweep }
    })
    showPopup(res.message || 'Pemindaian jaringan selesai!', 'success', sweep ? 'Subnet Sweep Selesai' : 'Pemindaian Selesai')
    await loadStats()
  } catch (err) {
    showPopup(err?.data?.detail || 'Gagal memindai jaringan.', 'error', 'Gagal Pemindaian')
  } finally {
    isScanning.value = false
    isSubnetSweep.value = false
  }
}

// Modal Handlers
const openAddModal = () => {
  isEditing.value = false
  editingId.value = null
  deviceForm.hostname = ''
  deviceForm.ip_address = ''
  deviceForm.device_type = 'pc'
  deviceForm.vendor = ''
  deviceForm.mac_address = '-'
  showModal.value = true
}

const openEditModal = (dev) => {
  isEditing.value = true
  editingId.value = dev.id
  deviceForm.hostname = dev.hostname || ''
  deviceForm.ip_address = dev.ip_address || ''
  deviceForm.device_type = dev.device_type || 'other'
  deviceForm.vendor = dev.vendor || ''
  deviceForm.mac_address = dev.mac_address || '-'
  showModal.value = true
}

const saveDevice = async () => {
  isSaving.value = true
  try {
    if (isEditing.value) {
      await apiFetch(`/network/devices/${editingId.value}`, {
        method: 'PUT',
        body: {
          hostname: deviceForm.hostname,
          ip_address: deviceForm.ip_address,
          device_type: deviceForm.device_type,
          vendor: deviceForm.vendor,
          mac_address: deviceForm.mac_address
        }
      })
      showPopup(`Data perangkat "${deviceForm.hostname}" berhasil diperbarui!`, 'success', 'Perangkat Diperbarui')
    } else {
      await apiFetch('/network/devices', {
        method: 'POST',
        body: {
          hostname: deviceForm.hostname,
          ip_address: deviceForm.ip_address,
          device_type: deviceForm.device_type,
          vendor: deviceForm.vendor,
          mac_address: deviceForm.mac_address
        }
      })
      showPopup(`Perangkat "${deviceForm.hostname}" (${deviceForm.ip_address}) berhasil didaftarkan ke monitor!`, 'success', 'Perangkat Ditambahkan')
    }
    showModal.value = false
    await loadStats()
  } catch (err) {
    showPopup(err?.data?.detail || 'Gagal menyimpan perangkat ke database.', 'error', 'Gagal Simpan')
  } finally {
    isSaving.value = false
  }
}

// Helpers
const getDeviceIcon = (type) => {
  switch (type) {
    case 'router': return 'ti ti-router'
    case 'pc': return 'ti ti-device-desktop'
    case 'phone': return 'ti ti-device-mobile'
    case 'cctv': return 'ti ti-video'
    case 'iot': return 'ti ti-device-tv'
    default: return 'ti ti-cpu'
  }
}

const getTypeBadgeClass = (type) => {
  switch (type) {
    case 'router': return 'bg-label-primary'
    case 'pc': return 'bg-label-info'
    case 'phone': return 'bg-label-success'
    case 'cctv': return 'bg-label-danger'
    case 'iot': return 'bg-label-warning'
    default: return 'bg-label-secondary'
  }
}

const getLatencyClass = (isOnline, latency) => {
  if (!isOnline) return 'offline'
  if (latency < 20) return 'fast'
  if (latency <= 80) return 'medium'
  return 'slow'
}

onMounted(() => {
  loadStats()
})
</script>
