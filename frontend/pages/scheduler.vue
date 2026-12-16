<template>
  <div class="page-container">
    <!-- Header Banner -->
    <div class="glass-card banner-card">
      <div class="banner-content">
        <div class="banner-title-area">
          <div class="badge-icon">
            <i class="ti ti-calendar-time"></i>
          </div>
          <div>
            <h1 class="page-title">Smart Scheduler & Penjadwalan</h1>
            <p class="page-subtitle">
              Atur rutinitas otomatis penerangan teras, jadwal upload konten YouTube, dan pengamanan rumah secara berkala.
            </p>
          </div>
        </div>

        <button class="btn btn-primary" @click="openModal = true">
          <i class="ti ti-plus"></i> Buat Jadwal Baru
        </button>
      </div>
    </div>

    <!-- MAIN SCHEDULES LIST -->
    <div class="section-container">
      <div class="section-header">
        <div>
          <h2 class="section-title">
            <i class="ti ti-clock-play text-primary"></i> Daftar Rutinitas & Jadwal
          </h2>
          <p class="section-subtitle">Jadwal yang sedang aktif akan otomatis dieksekusi oleh sistem.</p>
        </div>

        <div class="category-tabs">
          <button 
            v-for="cat in categories" 
            :key="cat" 
            class="tab-btn"
            :class="{ 'active': selectedCategory === cat }"
            @click="selectedCategory = cat"
          >
            {{ cat }}
          </button>
        </div>
      </div>

      <!-- Schedule Cards -->
      <div v-if="filteredSchedules.length === 0" class="glass-card empty-card">
        <i class="ti ti-calendar-event empty-icon"></i>
        <div>Belum ada jadwal dalam kategori ini. Klik "Buat Jadwal Baru" untuk menambahkan!</div>
      </div>

      <div v-else class="schedules-grid">
        <div 
          v-for="sch in filteredSchedules" 
          :key="sch.id" 
          class="glass-card schedule-card"
          :class="{ 'schedule-disabled': !sch.enabled }"
        >
          <div class="sch-header">
            <div class="sch-time-badge">
              <i class="ti ti-clock"></i> {{ sch.cron || '18:00' }}
            </div>
            <label class="switch">
              <input 
                type="checkbox" 
                :checked="sch.enabled" 
                @change="toggleSchedule(sch)"
              />
              <span class="slider round"></span>
            </label>
          </div>

          <div class="sch-body">
            <div class="sch-title">{{ sch.title }}</div>
            <div class="sch-desc">{{ sch.description || 'Tidak ada deskripsi' }}</div>
            
            <div class="sch-meta">
              <span class="meta-tag"><i class="ti ti-tag"></i> {{ sch.type || 'home' }}</span>
              <span class="meta-tag"><i class="ti ti-repeat"></i> {{ sch.recurrence || 'daily' }}</span>
            </div>
          </div>

          <div class="sch-actions">
            <button 
              class="btn btn-xs btn-outline" 
              :disabled="runningScheduleId === sch.id"
              @click="runScheduleNow(sch)"
            >
              <i class="ti ti-loader-2 spin-anim" v-if="runningScheduleId === sch.id"></i>
              <i class="ti ti-player-play" v-else></i>
              {{ runningScheduleId === sch.id ? 'Mengeksekusi...' : 'Jalankan Sekarang' }}
            </button>
            <button class="btn btn-xs btn-ghost text-danger ml-auto" @click="deleteSchedule(sch.id)">
              <i class="ti ti-trash"></i>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- MODAL CREATE SCHEDULE -->
    <div v-if="openModal" class="modal-backdrop" @click.self="openModal = false">
      <div class="glass-card modal-box">
        <div class="modal-header">
          <h3 class="modal-title"><i class="ti ti-calendar-plus text-primary"></i> Tambah Jadwal Baru</h3>
          <button class="btn-close" @click="openModal = false">&times;</button>
        </div>

        <form @submit.prevent="handleCreateSchedule" class="modal-form">
          <div class="form-group">
            <label class="form-label">Nama / Judul Jadwal</label>
            <input 
              type="text" 
              v-model="newTitle" 
              placeholder="Contoh: Nyalakan Lampu Senja" 
              class="form-input" 
              required 
            />
          </div>

          <div class="form-row">
            <div class="form-group flex-1">
              <label class="form-label">Kategori</label>
              <select v-model="newType" class="form-select">
                <option value="home">Otomasi Rumah</option>
                <option value="youtube">Publikasi YouTube</option>
                <option value="security">Studio & Rutinitas</option>
              </select>
            </div>
            <div class="form-group flex-1">
              <label class="form-label">Waktu Eksekusi / Cron</label>
              <input type="text" v-model="newCron" placeholder="0 18 * * *" class="form-input" required />
            </div>
          </div>

          <div class="form-group">
            <label class="form-label">Deskripsi</label>
            <textarea v-model="newDesc" rows="2" class="form-input" placeholder="Keterangan singkat jadwal ini..."></textarea>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn btn-outline" @click="openModal = false">Batal</button>
            <button type="submit" class="btn btn-primary" :disabled="isSaving">
              {{ isSaving ? 'Menyimpan...' : 'Simpan Jadwal' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const { showSuccess, showError, showConfirm } = useAlertPopup()

const config = useRuntimeConfig()
const apiBase = config.public.apiBase || 'http://localhost:8000/api'

const schedules = ref([])
const selectedCategory = ref('Semua')
const categories = ['Semua', 'home', 'youtube', 'security']

const openModal = ref(false)
const newTitle = ref('')
const newType = ref('home')
const newCron = ref('0 18 * * *')
const newDesc = ref('')
const isSaving = ref(false)
const runningScheduleId = ref(null)

const filteredSchedules = computed(() => {
  if (selectedCategory.value === 'Semua') return schedules.value
  return schedules.value.filter(s => s.type === selectedCategory.value)
})

const fetchSchedules = async () => {
  try {
    const res = await $fetch(`${apiBase}/schedules`)
    schedules.value = res || []
  } catch (err) {
    console.error('Gagal mengambil jadwal:', err)
  }
}

const toggleSchedule = async (sch) => {
  const newState = !sch.enabled
  sch.enabled = newState
  try {
    await $fetch(`${apiBase}/schedules/${sch.id}`, {
      method: 'PUT',
      body: {
        title: sch.title,
        type: sch.type,
        description: sch.description,
        cron: sch.cron,
        enabled: newState
      }
    })
  } catch (err) {
    sch.enabled = !newState
    console.error('Gagal toggle jadwal:', err)
  }
}

const runScheduleNow = async (sch) => {
  runningScheduleId.value = sch.id
  try {
    const res = await $fetch(`${apiBase}/schedules/${sch.id}/run`, {
      method: 'POST'
    })
    await fetchSchedules()
    showSuccess(res?.message || `Jadwal "${sch.title}" berhasil dieksekusi seketika! 🚀`, 'Jadwal Berjalan')
  } catch (err) {
    console.error('Gagal menjalankan jadwal:', err)
    showError('Gagal menjalankan jadwal: ' + (err?.data?.detail || err.message), 'Eksekusi Gagal')
  } finally {
    runningScheduleId.value = null
  }
}

const deleteSchedule = async (id) => {
  const confirmed = await showConfirm('Apakah Anda yakin ingin menghapus jadwal ini?', {
    title: 'Hapus Jadwal',
    type: 'error',
    confirmText: 'Ya, Hapus'
  })
  if (!confirmed) return

  try {
    await $fetch(`${apiBase}/schedules/${id}`, {
      method: 'DELETE'
    })
    await fetchSchedules()
    showSuccess('Jadwal berhasil dihapus.', 'Jadwal Dihapus')
  } catch (err) {
    console.error('Gagal menghapus jadwal:', err)
    showError('Gagal menghapus jadwal: ' + err.message, 'Gagal Hapus')
  }
}

const handleCreateSchedule = async () => {
  isSaving.value = true
  try {
    await $fetch(`${apiBase}/schedules`, {
      method: 'POST',
      body: {
        title: newTitle.value,
        type: newType.value,
        cron: newCron.value,
        description: newDesc.value,
        enabled: true
      }
    })
    openModal.value = false
    newTitle.value = ''
    newDesc.value = ''
    await fetchSchedules()
    showSuccess('Jadwal baru berhasil dibuat! ⏰', 'Jadwal Dibuat')
  } catch (err) {
    console.error('Gagal membuat jadwal:', err)
    showError('Gagal membuat jadwal: ' + err.message, 'Gagal Simpan')
  } finally {
    isSaving.value = false
  }
}

onMounted(() => {
  fetchSchedules()
})
</script>
