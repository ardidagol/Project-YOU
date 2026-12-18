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

        <div style="display: flex; gap: 10px; flex-wrap: wrap;">
          <button class="btn btn-outline" @click="openNewYoutubeModal">
            <i class="ti ti-brand-youtube text-danger"></i> + Scheduler YouTube
          </button>
          <button class="btn btn-primary" @click="openModal = true">
            <i class="ti ti-plus"></i> Buat Jadwal Umum
          </button>
        </div>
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
            <div class="sch-header-actions">
              <label
                v-if="sch.type !== 'youtube'"
                class="switch"
                :title="sch.enabled ? 'Nonaktifkan Jadwal' : 'Aktifkan Jadwal'"
              >
                <input
                  type="checkbox"
                  :checked="Boolean(sch.enabled)"
                  :disabled="togglingScheduleId === sch.id"
                  @change="toggleSchedule(sch, $event)"
                />
                <span class="slider round"></span>
              </label>
              <button
                type="button"
                class="btn-delete-icon"
                title="Hapus Jadwal"
                @click="deleteSchedule(sch.id)"
              >
                <i class="ti ti-trash"></i>
              </button>
            </div>
          </div>

          <div class="sch-body">
            <div class="sch-title">{{ sch.title }}</div>
            <div class="sch-desc">{{ sch.description || 'Tidak ada deskripsi' }}</div>
            
            <div class="sch-meta">
              <span class="meta-tag"><i class="ti ti-tag"></i> {{ sch.type || 'home' }}</span>
              <span class="meta-tag"><i class="ti ti-repeat"></i> {{ sch.recurrence || 'daily' }}</span>
              <span v-if="sch.type === 'youtube' && sch.action_payload?.daily_limit" class="meta-tag">
                <i class="ti ti-upload"></i> Maks {{ sch.action_payload.daily_limit === 'unlimited' ? '∞' : sch.action_payload.daily_limit }}x/hari
              </span>
              <span v-if="sch.type === 'youtube'" class="meta-tag">
                <i class="ti ti-trash-x"></i> Hapus file {{ sch.action_payload?.auto_delete_days ?? 7 }}h
              </span>
            </div>

            <div
              v-if="sch.type === 'youtube' && sch.action_payload"
              style="margin-top: 10px; font-size: 12px; color: var(--text-gray); background: rgba(59,157,130,0.06); padding: 9px 11px; border-radius: 9px; border: 1px solid rgba(59,157,130,0.22); line-height: 1.5; word-break: break-word;"
            >
              <div><b>Folder:</b> {{ sch.action_payload.folder || '-' }}</div>
              <div>
                <b>Tema &amp; Kategori:</b> {{ findNicheLabel(sch.action_payload.niche) }} &bull;
                Cat {{ sch.action_payload.category || '28' }} &bull;
                {{ (sch.action_payload.privacy || 'public').toUpperCase() }} &bull;
                Judul: {{ sch.action_payload.ai_title_mode || 'hybrid' }}
              </div>
              <div v-if="sch.action_payload.last_message"><b>Status:</b> {{ sch.action_payload.last_message }}</div>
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
              <span>{{ runningScheduleId === sch.id ? 'Jalan...' : (sch.type === 'youtube' ? 'Jalankan' : 'Jalankan Sekarang') }}</span>
            </button>
            <button
              v-if="sch.type === 'youtube'"
              type="button"
              class="btn btn-xs btn-outline"
              @click="openEditYouTubeSchedule(sch)"
            >
              <i class="ti ti-settings"></i>
              <span>Edit Setup</span>
            </button>
            <NuxtLink
              v-if="sch.type === 'youtube'"
              to="/youtube"
              class="btn btn-xs btn-outline"
              style="text-decoration: none;"
            >
              <i class="ti ti-brand-youtube text-danger"></i>
              <span>Studio</span>
            </NuxtLink>
          </div>
        </div>
      </div>
    </div>

    <!-- MODAL CREATE HOME / GENERAL SCHEDULE -->
    <div v-if="openModal" class="modal-backdrop" @click.self="closeScheduleModal">
      <div class="glass-card modal-box" style="max-width: 520px; width: 95%;">
        <div class="modal-header">
          <h3 class="modal-title">
            <i class="ti ti-calendar-plus text-primary"></i>
            Tambah Jadwal Baru
          </h3>
          <button class="btn-close" @click="closeScheduleModal">&times;</button>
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
              <label class="form-label">Tipe Jadwal</label>
              <select v-model="newType" class="form-select" @change="onHomeTypeSwitch">
                <option value="home">Otomasi Rumah</option>
                <option value="youtube">Publikasi YouTube (Buka Setup Lengkap)</option>
                <option value="security">Studio &amp; Rutinitas</option>
              </select>
            </div>
            <div class="form-group flex-1">
              <label class="form-label">Waktu Eksekusi / Cron</label>
              <input type="text" v-model="newCron" placeholder="0 18 * * *" class="form-input" required />
            </div>
          </div>

          <div class="form-group">
            <label class="form-label">Catatan / Deskripsi Jadwal</label>
            <textarea v-model="newDesc" rows="2" class="form-input" placeholder="Keterangan singkat jadwal ini..."></textarea>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn btn-outline" @click="closeScheduleModal">Batal</button>
            <button type="submit" class="btn btn-primary" :disabled="isSaving">
              {{ isSaving ? 'Menyimpan...' : 'Simpan Jadwal' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- SHARED YOUTUBE SCHEDULER POPUP (SAMA PERSIS DENGAN TAB YOUTUBE STUDIO) -->
    <YoutubeSchedulerModal
      :show="ytModalOpen"
      :profile="editingYoutubeProfile"
      :categories="youtubeCategories"
      :niches="youtubeNiches"
      @close="ytModalOpen = false"
      @saved="fetchSchedules"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const { showSuccess, showError, showConfirm } = useAlertPopup()
const { apiFetch } = useApi()

const schedules = ref([])
const selectedCategory = ref('Semua')
const categories = ['Semua', 'home', 'youtube', 'security']

const openModal = ref(false)
const ytModalOpen = ref(false)
const editingYoutubeProfile = ref(null)
const newTitle = ref('')
const newType = ref('home')
const newCron = ref('0 18 * * *')
const newDesc = ref('')
const youtubeCategories = ref([])
const youtubeNiches = ref([])
const isSaving = ref(false)
const runningScheduleId = ref(null)
const togglingScheduleId = ref(null)

const fetchYoutubeCategories = async () => {
  try {
    const res = await apiFetch('/youtube/categories')
    if (Array.isArray(res?.categories)) youtubeCategories.value = res.categories
    if (Array.isArray(res?.niches)) youtubeNiches.value = res.niches
  } catch (err) {
    console.error('Gagal mengambil kategori YouTube:', err)
  }
}

const findNicheLabel = (key) => {
  const n = youtubeNiches.value.find(item => item.key === key)
  return n ? n.label : (key || 'Umum')
}

const closeScheduleModal = () => {
  openModal.value = false
}

const openNewYoutubeModal = () => {
  editingYoutubeProfile.value = null
  ytModalOpen.value = true
}

const onHomeTypeSwitch = () => {
  if (newType.value === 'youtube') {
    openModal.value = false
    newType.value = 'home'
    openNewYoutubeModal()
  }
}

const openEditYouTubeSchedule = (sch) => {
  editingYoutubeProfile.value = { ...sch }
  ytModalOpen.value = true
}

const filteredSchedules = computed(() => {
  if (selectedCategory.value === 'Semua') return schedules.value
  return schedules.value.filter(s => s.type === selectedCategory.value)
})

const fetchSchedules = async () => {
  try {
    const res = await apiFetch('/schedules')
    schedules.value = res || []
  } catch (err) {
    console.error('Gagal mengambil jadwal:', err)
  }
}

const toggleSchedule = async (sch, event) => {
  const previousState = Boolean(sch.enabled)
  const newState = event?.target ? Boolean(event.target.checked) : !previousState
  sch.enabled = newState
  togglingScheduleId.value = sch.id
  try {
    const res = await apiFetch(`/schedules/${sch.id}`, {
      method: 'PATCH',
      body: {
        enabled: newState
      }
    })
    sch.enabled = res?.enabled !== undefined ? Boolean(res.enabled) : newState
  } catch (err) {
    sch.enabled = previousState
    if (event?.target) {
      event.target.checked = previousState
    }
    console.error('Gagal toggle jadwal:', err)
    showError('Gagal mengubah status jadwal: ' + (err?.data?.detail || err.message), 'Gagal Toggle')
  } finally {
    togglingScheduleId.value = null
  }
}

const runScheduleNow = async (sch) => {
  runningScheduleId.value = sch.id
  try {
    const res = await apiFetch(`/schedules/${sch.id}/run`, {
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
    await apiFetch(`/schedules/${id}`, {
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
  const confirmed = await showConfirm(
    `Yakin ingin menyimpan jadwal baru "${newTitle.value}" (${newType.value})?`,
    { title: 'Konfirmasi Buat Jadwal', type: 'warning', confirmText: 'Ya, Simpan' }
  )
  if (!confirmed) return

  isSaving.value = true
  try {
    await apiFetch('/schedules', {
      method: 'POST',
      body: {
        title: newTitle.value,
        type: newType.value,
        cron: newCron.value,
        description: newDesc.value,
        enabled: true
      }
    })
    closeScheduleModal()
    newTitle.value = ''
    newDesc.value = ''
    await fetchSchedules()
    showSuccess('Jadwal baru berhasil dibuat! ⏰', 'Tersimpan')
  } catch (err) {
    console.error('Gagal menyimpan jadwal:', err)
    showError('Gagal menyimpan jadwal: ' + (err?.data?.detail || err.message), 'Gagal Simpan')
  } finally {
    isSaving.value = false
  }
}

onMounted(() => {
  fetchYoutubeCategories()
  fetchSchedules()
})
</script>
