<template>
  <div class="page-container">
    <!-- Top Header Banner -->
    <div class="glass-card banner-card">
      <div class="banner-content">
        <div class="banner-title-area">
          <div class="badge-icon">
            <i class="ti ti-home"></i>
          </div>
          <div>
            <h1 class="page-title">Pusat Aktivitas & Kontrol Rumah</h1>
            <p class="page-subtitle">
              Pantau dan kendalikan penerangan teras, AC studio, hiburan, dan otomasi rumah secara terpusat.
            </p>
          </div>
        </div>

        <!-- Quick Stats -->
        <div class="quick-stats-grid">
          <div class="stat-mini-card">
            <i class="ti ti-devices text-primary"></i>
            <div>
              <div class="stat-val">{{ devices.length }}</div>
              <div class="stat-lbl">Perangkat</div>
            </div>
          </div>
          <div class="stat-mini-card">
            <i class="ti ti-bulb text-success"></i>
            <div>
              <div class="stat-val">{{ onlineCount }}</div>
              <div class="stat-lbl">Menyala</div>
            </div>
          </div>
          <div class="stat-mini-card">
            <i class="ti ti-temperature text-warning"></i>
            <div>
              <div class="stat-val">26.5°C</div>
              <div class="stat-lbl">Suhu Studio</div>
            </div>
          </div>
          <div class="stat-mini-card">
            <i class="ti ti-shield-check text-info"></i>
            <div>
              <div class="stat-val">Aman</div>
              <div class="stat-lbl">Sistem CCTV</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- PRESET SUASANA (SCENES) -->
    <div class="section-container">
      <div class="section-header">
        <div>
          <h2 class="section-title">
            <i class="ti ti-sparkles text-warning"></i> Preset Suasana (Scenes)
          </h2>
          <p class="section-subtitle">Aktifkan kombinasi perangkat sekaligus dengan satu klik.</p>
        </div>
      </div>

      <div class="scenes-grid">
        <div 
          v-for="scene in scenes" 
          :key="scene.id" 
          class="glass-card scene-card"
          :class="{ 'scene-active': activeSceneId === scene.id }"
          @click="triggerScene(scene)"
        >
          <div class="scene-icon-wrap" :style="{ backgroundColor: scene.color + '22', color: scene.color }">
            <i :class="getSceneIcon(scene.icon)"></i>
          </div>
          <div class="scene-info">
            <div class="scene-name">{{ scene.name }}</div>
            <div class="scene-desc">{{ scene.description }}</div>
          </div>
          <button class="btn btn-sm btn-ghost scene-btn" :disabled="activatingScene">
            <i class="ti ti-player-play"></i> Aktifkan
          </button>
        </div>
      </div>
    </div>

    <!-- DAFTAR PERANGKAT RUMAH -->
    <div class="section-container">
      <div class="section-header">
        <div>
          <h2 class="section-title">
            <i class="ti ti-adjustments-horizontal text-primary"></i> Perangkat Rumah
          </h2>
          <p class="section-subtitle">Kendali langsung status On/Off, dimmer lampu, dan suhu.</p>
        </div>

        <!-- Room Filter Tabs -->
        <div class="room-tabs">
          <button 
            v-for="room in availableRooms" 
            :key="room" 
            class="tab-btn"
            :class="{ 'active': selectedRoom === room }"
            @click="selectedRoom = room"
          >
            {{ room }}
          </button>
        </div>
      </div>

      <!-- Device Cards Grid -->
      <div class="devices-grid">
        <div 
          v-for="dev in filteredDevices" 
          :key="dev.id" 
          class="glass-card device-card"
          :class="{ 'device-on': dev.state }"
        >
          <div class="device-card-header">
            <div class="device-icon-wrap" :class="{ 'icon-active': dev.state }">
              <i :class="getDeviceIcon(dev.type, dev.icon)"></i>
            </div>
            <div class="device-switch">
              <label class="switch">
                <input 
                  type="checkbox" 
                  :checked="dev.state" 
                  @change="toggleDeviceState(dev)"
                />
                <span class="slider round"></span>
              </label>
            </div>
          </div>

          <div class="device-details">
            <div class="device-name">{{ dev.name }}</div>
            <div class="device-room"><i class="ti ti-map-pin"></i> {{ dev.room }}</div>
          </div>

          <!-- Extra Controls for Lights (Brightness & Color) -->
          <div v-if="dev.type === 'light'" class="device-controls">
            <div class="control-row">
              <span class="ctrl-label"><i class="ti ti-sun"></i> Kecerahan</span>
              <span class="ctrl-val">{{ dev.brightness }}%</span>
            </div>
            <input 
              type="range" 
              min="0" 
              max="100" 
              :value="dev.brightness" 
              class="range-slider"
              @change="updateBrightness(dev, $event.target.value)"
            />
          </div>

          <!-- Extra Controls for AC (Temperature) -->
          <div v-else-if="dev.type === 'ac'" class="device-controls">
            <div class="control-row">
              <span class="ctrl-label"><i class="ti ti-temperature"></i> Suhu AC</span>
              <span class="ctrl-val font-bold text-primary">{{ dev.temperature || 26 }}°C</span>
            </div>
            <div class="temp-buttons">
              <button class="btn btn-sm btn-outline" @click="changeTemp(dev, -1)">- 1°C</button>
              <button class="btn btn-sm btn-outline" @click="changeTemp(dev, 1)">+ 1°C</button>
            </div>
          </div>

          <!-- Gate / Camera indicator -->
          <div v-else class="device-controls">
            <div class="control-row">
              <span class="ctrl-label">Status</span>
              <span class="badge" :class="dev.state ? 'badge-success' : 'badge-secondary'">
                {{ dev.state ? 'Aktif' : 'Nonaktif' }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- RIWAYAT AKTIVITAS RUMAH -->
    <div class="section-container">
      <div class="section-header">
        <div>
          <h2 class="section-title">
            <i class="ti ti-history text-info"></i> Riwayat Aktivitas Rumah
          </h2>
          <p class="section-subtitle">Log aktivitas pergantian perangkat dan preset otomatis.</p>
        </div>
        <button class="btn btn-sm btn-outline" @click="fetchLogs">
          <i class="ti ti-refresh"></i> Refresh
        </button>
      </div>

      <div class="glass-card activity-log-card">
        <div v-if="logs.length === 0" class="empty-state">
          Belum ada riwayat aktivitas yang tercatat.
        </div>
        <div v-else class="activity-timeline">
          <div v-for="log in logs" :key="log.id" class="activity-item">
            <div class="activity-bullet" :class="'bullet-' + log.type"></div>
            <div class="activity-body">
              <div class="activity-msg">{{ log.message }}</div>
              <div class="activity-time">
                <i class="ti ti-clock"></i> {{ formatTime(log.created_at) }} &bull; <span class="tag-type">{{ log.type }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const { showSuccess, showError } = useAlertPopup()

const config = useRuntimeConfig()
const apiBase = config.public.apiBase || 'http://localhost:8000/api'

const devices = ref([])
const scenes = ref([])
const logs = ref([])
const selectedRoom = ref('Semua')
const activeSceneId = ref(null)
const activatingScene = ref(false)

const availableRooms = computed(() => {
  const rooms = new Set(['Semua'])
  devices.value.forEach(d => {
    if (d.room) rooms.add(d.room)
  })
  return Array.from(rooms)
})

const filteredDevices = computed(() => {
  if (selectedRoom.value === 'Semua') return devices.value
  return devices.value.filter(d => d.room === selectedRoom.value)
})

const onlineCount = computed(() => {
  return devices.value.filter(d => d.state).length
})

const fetchDevices = async () => {
  try {
    const res = await $fetch(`${apiBase}/devices`)
    devices.value = res || []
  } catch (err) {
    console.error('Gagal mengambil data perangkat:', err)
  }
}

const fetchScenes = async () => {
  try {
    const res = await $fetch(`${apiBase}/scenes`)
    scenes.value = res || []
  } catch (err) {
    console.error('Gagal mengambil data scenes:', err)
  }
}

const fetchLogs = async () => {
  try {
    const res = await $fetch(`${apiBase}/activity-logs?limit=15`)
    logs.value = res || []
  } catch (err) {
    console.error('Gagal mengambil activity logs:', err)
  }
}

const toggleDeviceState = async (dev) => {
  const newState = !dev.state
  dev.state = newState
  try {
    await $fetch(`${apiBase}/devices/${dev.id}`, {
      method: 'PATCH',
      body: { state: newState }
    })
    fetchLogs()
  } catch (err) {
    dev.state = !newState
    console.error('Gagal mengubah state perangkat:', err)
  }
}

const updateBrightness = async (dev, val) => {
  const brightness = parseInt(val)
  dev.brightness = brightness
  try {
    await $fetch(`${apiBase}/devices/${dev.id}`, {
      method: 'PATCH',
      body: { brightness }
    })
  } catch (err) {
    console.error('Gagal mengubah kecerahan:', err)
  }
}

const changeTemp = async (dev, delta) => {
  const current = dev.temperature || 26.0
  const newTemp = Math.min(30, Math.max(16, current + delta))
  dev.temperature = newTemp
  try {
    await $fetch(`${apiBase}/devices/${dev.id}`, {
      method: 'PATCH',
      body: { temperature: newTemp }
    })
    fetchLogs()
  } catch (err) {
    console.error('Gagal mengubah suhu:', err)
  }
}

const triggerScene = async (scene) => {
  activatingScene.value = true
  activeSceneId.value = scene.id
  try {
    await $fetch(`${apiBase}/scenes/${scene.id}/activate`, {
      method: 'POST'
    })
    await fetchDevices()
    await fetchLogs()
    showSuccess(`Preset suasana "${scene.name}" berhasil diaktifkan ke seluruh perangkat studio! 🌟`, 'Preset Suasana Aktif')
  } catch (err) {
    console.error('Gagal mengaktifkan scene:', err)
    showError(`Gagal mengaktifkan suasana "${scene.name}": ` + (err?.data?.detail || err.message), 'Gagal Mengaktifkan')
  } finally {
    activatingScene.value = false
    setTimeout(() => {
      activeSceneId.value = null
    }, 2000)
  }
}

const getSceneIcon = (iconName) => {
  switch (iconName) {
    case 'Sun': return 'ti ti-sun'
    case 'Tv': return 'ti ti-device-tv'
    case 'Moon': return 'ti ti-moon'
    case 'LogOut': return 'ti ti-logout'
    case 'Video': return 'ti ti-video'
    default: return 'ti ti-sparkles'
  }
}

const getDeviceIcon = (type, iconName) => {
  switch (type) {
    case 'light': return 'ti ti-bulb'
    case 'ac': return 'ti ti-air-conditioning'
    case 'fan': return 'ti ti-wind'
    case 'tv': return 'ti ti-device-tv'
    case 'camera': return 'ti ti-camera'
    case 'gate': return 'ti ti-door'
    default: return 'ti ti-devices'
  }
}

const formatTime = (isoString) => {
  if (!isoString) return '-'
  try {
    const d = new Date(isoString)
    return d.toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return isoString
  }
}

onMounted(() => {
  fetchDevices()
  fetchScenes()
  fetchLogs()
})
</script>
