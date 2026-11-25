<template>
  <div class="space-y-6 max-w-7xl mx-auto pb-12">
    <!-- WELCOME BANNER (Identik Teras Studio) -->
    <div class="welcome-banner">
      <!-- Glow background -->
      <div class="glow-bg"></div>

      <div class="banner-inner">
        <div class="banner-text-col">
          <div class="banner-pill">
            <i class="ti ti-sparkles text-warning"></i>
            <span>Project YOU Control Center</span>
          </div>
          <h1 class="welcome-heading">
            Halo, {{ userDisplayName }}! 👋
          </h1>
          <p class="welcome-sub">
            Semua sistem rumah pintar, studio pemotong video, dan jadwal otomatisasi YouTube berjalan normal.
          </p>
        </div>

        <!-- Quick Scene Pill -->
        <div class="scene-pill-card">
          <div class="scene-pill-icon">
            <i class="ti ti-sun text-warning"></i>
          </div>
          <div>
            <span class="scene-pill-label">Mode Rumah Aktif</span>
            <span class="scene-pill-val">Selamat Pagi</span>
            <span class="scene-pill-sub">Suhu 26.5°C • Keamanan Siaga</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 4 TOP SUMMARY KPI CARDS -->
    <div class="kpi-grid">
      <!-- Card 1: Perangkat Rumah -->
      <NuxtLink to="/home-control" class="kpi-card group-link">
        <div class="kpi-top">
          <span class="kpi-label">Perangkat Rumah</span>
          <div class="kpi-icon-box bg-emerald">
            <i class="ti ti-home"></i>
          </div>
        </div>
        <div class="kpi-value">
          {{ onlineDevicesCount }} <span class="kpi-value-sub">/ {{ devices.length }} Aktif</span>
        </div>
        <div class="kpi-progress-bar">
          <div 
            class="kpi-progress-fill bg-emerald"
            :style="{ width: `${devices.length ? Math.round((onlineDevicesCount / devices.length) * 100) : 50}%` }"
          ></div>
        </div>
        <p class="kpi-footer">
          <span>Buka kontrol rumah</span>
          <i class="ti ti-arrow-up-right text-emerald"></i>
        </p>
      </NuxtLink>

      <!-- Card 2: Pemotong Video -->
      <NuxtLink to="/video-cutter" class="kpi-card group-link">
        <div class="kpi-top">
          <span class="kpi-label">Pemotong Video</span>
          <div class="kpi-icon-box bg-teal">
            <i class="ti ti-scissors"></i>
          </div>
        </div>
        <div class="kpi-value text-teal">
          Siap Digunakan
        </div>
        <p class="kpi-desc">Fast trim & potong video browser</p>
        <p class="kpi-footer text-teal">
          <span>Mulai potong video</span>
          <i class="ti ti-arrow-up-right"></i>
        </p>
      </NuxtLink>

      <!-- Card 3: YouTube Studio -->
      <NuxtLink to="/youtube" class="kpi-card group-link">
        <div class="kpi-top">
          <span class="kpi-label">YouTube Studio</span>
          <div class="kpi-icon-box bg-red">
            <i class="ti ti-brand-youtube"></i>
          </div>
        </div>
        <div class="kpi-value">
          Online <span class="kpi-value-sub">• Auto Scheduler</span>
        </div>
        <p class="kpi-desc">Upload & kelola video konten teras</p>
        <p class="kpi-footer text-red">
          <span>Buka YouTube Studio</span>
          <i class="ti ti-arrow-up-right"></i>
        </p>
      </NuxtLink>

      <!-- Card 4: Jadwal Rutinitas -->
      <NuxtLink to="/scheduler" class="kpi-card group-link">
        <div class="kpi-top">
          <span class="kpi-label">Jadwal Berikutnya</span>
          <div class="kpi-icon-box bg-indigo">
            <i class="ti ti-clock"></i>
          </div>
        </div>
        <div class="kpi-value font-mono text-indigo">
          {{ nextScheduleTime }}
        </div>
        <p class="kpi-desc truncate">{{ nextScheduleTitle }}</p>
        <p class="kpi-footer text-indigo">
          <span>Lihat semua jadwal</span>
          <i class="ti ti-arrow-up-right"></i>
        </p>
      </NuxtLink>
    </div>

    <!-- QUICK ACTIONS BAR -->
    <div class="quick-actions-card">
      <div class="quick-actions-label">
        Aksi Cepat Project YOU
      </div>
      <div class="quick-actions-grid">
        <NuxtLink to="/video-cutter" class="action-tile group-tile">
          <div class="tile-icon bg-emerald">
            <i class="ti ti-scissors"></i>
          </div>
          <div>
            <span class="tile-title">Potong Video</span>
            <span class="tile-sub">Trimmer instan</span>
          </div>
        </NuxtLink>

        <NuxtLink to="/youtube" class="action-tile group-tile">
          <div class="tile-icon bg-red">
            <i class="ti ti-brand-youtube"></i>
          </div>
          <div>
            <span class="tile-title">Upload YouTube</span>
            <span class="tile-sub">Publish video</span>
          </div>
        </NuxtLink>

        <button @click="triggerModeStudio" class="action-tile group-tile text-left">
          <div class="tile-icon bg-indigo">
            <i class="ti ti-sparkles"></i>
          </div>
          <div>
            <span class="tile-title">Mode Studio</span>
            <span class="tile-sub">Siap rekaman</span>
          </div>
        </button>

        <NuxtLink to="/scheduler" class="action-tile group-tile">
          <div class="tile-icon bg-amber">
            <i class="ti ti-calendar-time"></i>
          </div>
          <div>
            <span class="tile-title">Smart Scheduler</span>
            <span class="tile-sub">Jadwal &amp; rutinitas</span>
          </div>
        </NuxtLink>
      </div>
    </div>

    <!-- MAIN TWO COLUMNS -->
    <div class="main-columns-grid">
      <!-- LEFT COLUMN: SAKLAR CEPAT & JADWAL HARI INI -->
      <div class="left-col space-y-6">
        <!-- SAKLAR CEPAT PERANGKAT TERAS -->
        <div class="dashboard-box">
          <div class="box-header">
            <h3 class="box-title">
              <i class="ti ti-power text-emerald"></i>
              Saklar Cepat Perangkat Teras
            </h3>
            <NuxtLink to="/home-control" class="box-link">
              Buka Semua Perangkat &rarr;
            </NuxtLink>
          </div>

          <div class="switches-grid">
            <div 
              v-for="dev in quickDevices" 
              :key="dev.id"
              class="switch-tile"
              :class="{ 'switch-on': dev.state }"
            >
              <div class="switch-tile-left">
                <div class="switch-icon-box" :class="{ 'icon-active': dev.state }">
                  <i :class="getDeviceIcon(dev.type)"></i>
                </div>
                <div class="truncate">
                  <span class="switch-name truncate">{{ dev.name }}</span>
                  <span class="switch-room truncate">{{ dev.room }}</span>
                </div>
              </div>

              <!-- Switch Toggle -->
              <label class="switch-ctrl">
                <input 
                  type="checkbox" 
                  :checked="dev.state" 
                  @change="toggleDevice(dev)"
                />
                <span class="slider-round"></span>
              </label>
            </div>
          </div>
        </div>

        <!-- JADWAL & RUTINITAS HARI INI -->
        <div class="dashboard-box">
          <div class="box-header">
            <h3 class="box-title">
              <i class="ti ti-calendar text-teal"></i>
              Jadwal & Rutinitas Hari Ini
            </h3>
            <NuxtLink to="/scheduler" class="box-link">
              Kelola Jadwal &rarr;
            </NuxtLink>
          </div>

          <div class="schedules-list">
            <div 
              v-for="sch in todaySchedules" 
              :key="sch.id"
              class="schedule-row"
            >
              <div class="schedule-left">
                <span class="sch-badge">{{ sch.cron || '18:00' }}</span>
                <div>
                  <span class="sch-name">{{ sch.title }}</span>
                  <span class="sch-sub">{{ sch.type || 'home' }} &bull; {{ sch.recurrence || 'daily' }}</span>
                </div>
              </div>

              <span class="badge" :class="sch.enabled ? 'badge-success' : 'badge-secondary'">
                {{ sch.enabled ? 'Aktif' : 'Non-aktif' }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- RIGHT COLUMN: STATUS CCTV & AKTIVITAS TERBARU -->
      <div class="right-col space-y-6">
        <!-- STATUS CCTV STUDIO -->
        <div class="dashboard-box">
          <div class="box-header">
            <h3 class="box-title">
              <i class="ti ti-camera text-info"></i>
              Pemantau CCTV Teras Depan
            </h3>
            <NuxtLink to="/cctv" class="box-link">Live Stream &rarr;</NuxtLink>
          </div>

          <div class="cctv-preview-card">
            <div class="cctv-screen">
              <div class="cctv-overlay">
                <span class="cctv-tag">CAM 01 &bull; REC</span>
                <span class="cctv-fps">30 FPS FHD</span>
              </div>
              <div class="cctv-placeholder">
                <i class="ti ti-video text-white text-3xl"></i>
                <span class="text-xs text-white/80 mt-1">Live Kamera Pintu Teras Utama</span>
              </div>
            </div>
            <div class="cctv-info-bar">
              <span class="text-xs font-bold text-success flex items-center gap-1">
                <span class="w-2 h-2 rounded-full bg-success"></span> Online & Aman
              </span>
              <span class="text-xs text-muted">Deteksi Gerakan Aktif</span>
            </div>
          </div>
        </div>

        <!-- AKTIVITAS TERBARU -->
        <div class="dashboard-box">
          <div class="box-header">
            <h3 class="box-title">
              <i class="ti ti-activity text-warning"></i>
              Log Aktivitas Terkini
            </h3>
          </div>

          <div class="activity-feed">
            <div v-for="log in recentLogs" :key="log.id" class="feed-item">
              <div class="feed-bullet"></div>
              <div>
                <div class="feed-msg">{{ log.message }}</div>
                <div class="feed-time">{{ formatTime(log.created_at) }}</div>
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
const { user } = useAuth()

const devices = ref([])
const schedules = ref([])
const recentLogs = ref([])

const userDisplayName = computed(() => {
  return user.value?.display_name || user.value?.full_name || user.value?.username || 'Ardianto (Teras Master)'
})

const onlineDevicesCount = computed(() => {
  return devices.value.filter(d => d.state).length
})

const quickDevices = computed(() => {
  return devices.value.slice(0, 4)
})

const todaySchedules = computed(() => {
  return schedules.value.slice(0, 4)
})

const nextScheduleTime = computed(() => {
  const active = schedules.value.find(s => s.enabled)
  return active?.cron || '18:00'
})

const nextScheduleTitle = computed(() => {
  const active = schedules.value.find(s => s.enabled)
  return active?.title || 'Nyalakan Lampu Teras Depan'
})

const fetchDashboardData = async () => {
  try {
    const [devRes, schRes, logRes] = await Promise.all([
      $fetch(`${apiBase}/devices`).catch(() => []),
      $fetch(`${apiBase}/schedules`).catch(() => []),
      $fetch(`${apiBase}/activity-logs?limit=5`).catch(() => [])
    ])
    devices.value = devRes || []
    schedules.value = schRes || []
    recentLogs.value = logRes || []
  } catch (err) {
    console.error('Error fetching dashboard data:', err)
  }
}

const toggleDevice = async (dev) => {
  const newState = !dev.state
  dev.state = newState
  try {
    await $fetch(`${apiBase}/devices/${dev.id}`, {
      method: 'PATCH',
      body: { state: newState }
    })
  } catch (err) {
    dev.state = !newState
  }
}

const triggerModeStudio = async () => {
  try {
    await $fetch(`${apiBase}/scenes/scene_studio_mode/activate`, { method: 'POST' })
    showSuccess('Mode Studio Rekaman Berhasil Diaktifkan! 🎬', 'Mode Studio Aktif')
    await fetchDashboardData()
  } catch (err) {
    console.error(err)
    showError('Gagal mengaktifkan Mode Studio: ' + (err?.data?.detail || err.message), 'Gagal Mengaktifkan')
  }
}

const getDeviceIcon = (type) => {
  switch (type) {
    case 'light': return 'ti ti-bulb'
    case 'ac': return 'ti ti-wind'
    case 'fan': return 'ti ti-wind'
    case 'tv': return 'ti ti-device-tv'
    case 'camera': return 'ti ti-camera'
    case 'gate': return 'ti ti-door'
    default: return 'ti ti-devices'
  }
}

const formatTime = (iso) => {
  if (!iso) return 'Baru saja'
  try {
    return new Date(iso).toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return iso
  }
}

onMounted(() => {
  fetchDashboardData()
})
</script>
