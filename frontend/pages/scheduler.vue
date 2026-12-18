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
              <span v-if="sch.type === 'youtube' && sch.action_payload?.daily_limit" class="meta-tag">
                <i class="ti ti-upload"></i> Maks {{ sch.action_payload.daily_limit === 'unlimited' ? '∞' : sch.action_payload.daily_limit }}x/hari
              </span>
              <span v-if="sch.type === 'youtube'" class="meta-tag">
                <i class="ti ti-trash-x"></i> Hapus file {{ sch.action_payload?.auto_delete_days ?? 7 }}h
              </span>
            </div>

            <div
              v-if="sch.type === 'youtube' && sch.action_payload"
              style="margin-top: 8px; font-size: 11.5px; color: var(--text-gray); background: rgba(59,157,130,0.06); padding: 7px 10px; border-radius: 8px; border: 1px solid var(--border-color);"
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
              {{ runningScheduleId === sch.id ? 'Mengeksekusi...' : 'Jalankan Sekarang' }}
            </button>
            <button
              v-if="sch.type === 'youtube'"
              type="button"
              class="btn btn-xs btn-outline"
              @click="openEditYouTubeSchedule(sch)"
            >
              <i class="ti ti-settings"></i> Edit Setup
            </button>
            <NuxtLink
              v-if="sch.type === 'youtube'"
              to="/youtube"
              class="btn btn-xs btn-outline"
              style="text-decoration: none;"
            >
              <i class="ti ti-brand-youtube text-danger"></i> Studio
            </NuxtLink>
            <button class="btn btn-xs btn-ghost text-danger ml-auto" @click="deleteSchedule(sch.id)">
              <i class="ti ti-trash"></i>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- MODAL CREATE / EDIT SCHEDULE -->
    <div v-if="openModal" class="modal-backdrop" @click.self="closeScheduleModal">
      <div class="glass-card modal-box" style="max-width: 680px; width: 96%; max-height: 92vh; overflow-y: auto;">
        <div class="modal-header">
          <h3 class="modal-title">
            <i class="ti ti-calendar-plus text-primary"></i>
            {{ editingYoutubeScheduleId ? 'Edit Setup Jadwal YouTube (Sinkron ke YouTube Studio)' : 'Tambah Jadwal Baru' }}
          </h3>
          <button class="btn-close" @click="closeScheduleModal">&times;</button>
        </div>

        <form @submit.prevent="handleCreateSchedule" class="modal-form">
          <div class="form-group">
            <label class="form-label">Nama / Judul Jadwal</label>
            <input 
              type="text" 
              v-model="newTitle" 
              placeholder="Contoh: Misteri Receh / Nyalakan Lampu Senja" 
              class="form-input" 
              required 
            />
          </div>

          <div class="form-row">
            <div class="form-group flex-1">
              <label class="form-label">Tipe Jadwal</label>
              <select v-model="newType" class="form-select" :disabled="Boolean(editingYoutubeScheduleId)">
                <option value="home">Otomasi Rumah</option>
                <option value="youtube">Publikasi YouTube</option>
                <option value="security">Studio &amp; Rutinitas</option>
              </select>
            </div>
            <div class="form-group flex-1" v-if="newType !== 'youtube'">
              <label class="form-label">Waktu Eksekusi / Cron</label>
              <input type="text" v-model="newCron" placeholder="0 18 * * *" class="form-input" required />
            </div>
            <div class="form-group flex-1" v-else>
              <label class="form-label">Jam Upload (pisahkan koma, maks 10)</label>
              <input type="text" v-model="newCron" placeholder="09:00, 17:00" class="form-input" required />
            </div>
          </div>

          <div v-if="newType === 'youtube'" style="display: flex; flex-direction: column; gap: 10px; padding: 12px; border-radius: 10px; border: 1px solid rgba(59,157,130,0.28); background: rgba(59,157,130,0.04);">
            <div style="font-size: 12px; font-weight: 700; color: var(--text-main);">
              Pengaturan Setup YouTube (Terhubung 2 Arah dengan Tab YouTube Studio)
            </div>
            <div class="form-row">
              <div class="form-group flex-1">
                <label class="form-label">Path Folder Video YouTube</label>
                <input type="text" v-model="newYtFolder" placeholder="/media/youtube/ROGER" class="form-input" required />
              </div>
              <div class="form-group" style="width: 140px;">
                <label class="form-label">Kuota / Hari (1-10)</label>
                <select v-model="newYtDailyLimit" class="form-select">
                  <option v-for="n in 10" :key="n" :value="String(n)">{{ n }}x / Hari</option>
                  <option value="unlimited">Tanpa Batas</option>
                </select>
              </div>
              <div class="form-group" style="width: 130px;">
                <label class="form-label">Auto-Hapus (Hari)</label>
                <input type="number" v-model.number="newYtRetentionDays" min="0" max="365" class="form-input" />
              </div>
            </div>

            <div class="form-row">
              <div class="form-group flex-1">
                <label class="form-label">Tema / Niche Konten</label>
                <select v-model="newYtNiche" class="form-select" @change="onSchedulerNicheChanged">
                  <option v-for="n in youtubeNiches" :key="n.key" :value="n.key">
                    {{ n.label }} ({{ n.sample_channels }})
                  </option>
                </select>
              </div>
              <div class="form-group flex-1">
                <label class="form-label">Kategori Resmi YouTube</label>
                <select v-model="newYtCategory" class="form-select">
                  <option v-for="cat in youtubeCategories" :key="cat.id" :value="cat.id">
                    {{ cat.label }} ({{ cat.id }})
                  </option>
                </select>
              </div>
            </div>

            <div class="form-row">
              <div class="form-group flex-1">
                <label class="form-label">Visibilitas Upload</label>
                <select v-model="newYtPrivacy" class="form-select">
                  <option value="public">Public (Publik)</option>
                  <option value="unlisted">Unlisted (Hanya Link)</option>
                  <option value="private">Private (Pribadi)</option>
                </select>
              </div>
              <div class="form-group flex-1">
                <label class="form-label">Racik Judul Menarik Otomatis</label>
                <select v-model="newYtAiMode" class="form-select">
                  <option value="hybrid">Hybrid (Gemini AI + Smart Lokal)</option>
                  <option value="local">Smart Rule Lokal Saja</option>
                  <option value="gemini">Gemini AI Utama</option>
                  <option value="off">Nama File Asli</option>
                </select>
              </div>
              <div class="form-group flex-1">
                <label class="form-label">Thumbnail Otomatis</label>
                <select v-model="newYtThumbMode" class="form-select">
                  <option value="auto_frame">Auto-Frame (FFmpeg) / Sidecar</option>
                  <option value="custom_default">Thumbnail Default Server</option>
                  <option value="none">Bawaan YouTube</option>
                </select>
              </div>
            </div>

            <div class="form-group">
              <label class="form-label">Tags Video (Pisahkan dengan koma)</label>
              <textarea v-model="newYtTags" rows="2" class="form-input" placeholder="tag1, tag2, tag3..."></textarea>
            </div>
          </div>

          <div class="form-group">
            <label class="form-label">Catatan / Deskripsi Jadwal</label>
            <textarea v-model="newDesc" rows="2" class="form-input" placeholder="Keterangan singkat jadwal ini..."></textarea>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn btn-outline" @click="closeScheduleModal">Batal</button>
            <button type="submit" class="btn btn-primary" :disabled="isSaving">
              {{ isSaving ? 'Menyimpan...' : (editingYoutubeScheduleId ? 'Simpan Perubahan Setup' : 'Simpan Jadwal') }}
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
const { apiFetch } = useApi()

const schedules = ref([])
const selectedCategory = ref('Semua')
const categories = ['Semua', 'home', 'youtube', 'security']

const openModal = ref(false)
const editingYoutubeScheduleId = ref(null)
const newTitle = ref('')
const newType = ref('home')
const newCron = ref('0 18 * * *')
const newDesc = ref('')
const newYtFolder = ref('/media/youtube')
const newYtRetentionDays = ref(7)
const newYtDailyLimit = ref('2')
const newYtNiche = ref('diskusi_kritis')
const newYtCategory = ref('28')
const newYtPrivacy = ref('public')
const newYtAiMode = ref('hybrid')
const newYtThumbMode = ref('auto_frame')
const newYtTags = ref('')
const youtubeCategories = ref([])
const youtubeNiches = ref([])
const isSaving = ref(false)
const runningScheduleId = ref(null)

const fetchYoutubeCategories = async () => {
  try {
    const res = await apiFetch('/youtube/categories')
    if (Array.isArray(res?.categories)) youtubeCategories.value = res.categories
    if (Array.isArray(res?.niches)) {
      youtubeNiches.value = res.niches
      if (!newYtTags.value) onSchedulerNicheChanged()
    }
  } catch (err) {
    console.error('Gagal mengambil kategori YouTube:', err)
  }
}

const findNicheLabel = (key) => {
  const n = youtubeNiches.value.find(item => item.key === key)
  return n ? n.label : (key || 'Umum')
}

const onSchedulerNicheChanged = () => {
  const found = youtubeNiches.value.find(n => n.key === newYtNiche.value)
  if (!found) return
  newYtCategory.value = found.youtube_category_id || newYtCategory.value
  if (found.tags) newYtTags.value = found.tags
}

const closeScheduleModal = () => {
  openModal.value = false
  editingYoutubeScheduleId.value = null
}

const openEditYouTubeSchedule = (sch) => {
  const p = sch.action_payload || {}
  editingYoutubeScheduleId.value = sch.id
  newTitle.value = sch.title || ''
  newType.value = 'youtube'
  newDesc.value = sch.description || ''
  newCron.value = Array.isArray(p.upload_times) && p.upload_times.length ? p.upload_times.join(', ') : (sch.cron || '09:00, 17:00')
  newYtFolder.value = p.folder || '/media/youtube'
  newYtRetentionDays.value = p.auto_delete_days ?? 7
  newYtDailyLimit.value = String(p.daily_limit || '2')
  newYtNiche.value = p.niche || 'diskusi_kritis'
  newYtCategory.value = String(p.category || '28')
  newYtPrivacy.value = p.privacy || 'public'
  newYtAiMode.value = p.ai_title_mode || 'hybrid'
  newYtThumbMode.value = p.thumbnail_mode || 'auto_frame'
  newYtTags.value = p.tags || ''
  openModal.value = true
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

const toggleSchedule = async (sch) => {
  const newState = !sch.enabled
  sch.enabled = newState
  try {
    await apiFetch(`/schedules/${sch.id}`, {
      method: 'PUT',
      body: {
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
    editingYoutubeScheduleId.value
      ? `Yakin ingin memperbarui setup jadwal YouTube "${newTitle.value}"? Perubahan akan langsung sinkron ke YouTube Studio.`
      : `Yakin ingin menyimpan jadwal baru "${newTitle.value}" (${newType.value})?`,
    { title: editingYoutubeScheduleId.value ? 'Konfirmasi Update Setup' : 'Konfirmasi Buat Jadwal', type: 'warning', confirmText: 'Ya, Simpan' }
  )
  if (!confirmed) return

  isSaving.value = true
  try {
    if (newType.value === 'youtube') {
      const times = newCron.value
        .split(',')
        .map(s => s.trim())
        .filter(s => /^([01]?\d|2[0-3]):[0-5]\d$/.test(s))
      const body = {
        title: newTitle.value,
        description_note: newDesc.value || undefined,
        folder: newYtFolder.value.trim(),
        mode: times.length > 0 ? 'specific_days' : 'asap',
        upload_times: times.length > 0 ? times : ['09:00', '17:00'],
        daily_limit: newYtDailyLimit.value || '2',
        niche: newYtNiche.value || 'diskusi_kritis',
        category: newYtCategory.value || '28',
        privacy: newYtPrivacy.value || 'public',
        ai_title_mode: newYtAiMode.value || 'hybrid',
        thumbnail_mode: newYtThumbMode.value || 'auto_frame',
        tags: newYtTags.value,
        auto_delete_days: Math.max(0, Math.min(365, Number(newYtRetentionDays.value) || 0)),
        enabled: true
      }
      if (editingYoutubeScheduleId.value) {
        await apiFetch(`/youtube/schedulers/${editingYoutubeScheduleId.value}`, { method: 'PUT', body })
      } else {
        await apiFetch('/youtube/schedulers', { method: 'POST', body })
      }
    } else {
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
    }
    const wasEditing = Boolean(editingYoutubeScheduleId.value)
    closeScheduleModal()
    newTitle.value = ''
    newDesc.value = ''
    await fetchSchedules()
    showSuccess(wasEditing ? 'Setup jadwal YouTube berhasil diperbarui & tersinkron!' : 'Jadwal baru berhasil dibuat! ⏰', 'Tersimpan')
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
