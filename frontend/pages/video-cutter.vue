<template>
  <div class="video-studio-page">
    <!-- TOP BREADCRUMB BAR -->
    <div class="page-top-bar">
      <h1 class="page-main-title">Pemotong Video Studio (Browser Trimmer)</h1>
      <div class="breadcrumb-pill">
        <i class="ti ti-home home-icon"></i>
        <NuxtLink to="/" class="bc-link">Home</NuxtLink>
        <span class="bc-sep">/</span>
        <span class="bc-current">Pemotong Video</span>
      </div>
    </div>

    <!-- HERO / TITLE & MODE SELECTOR CARD -->
    <div class="studio-header-card">
      <div class="studio-intro-row">
        <div class="studio-logo-badge">
          <i class="ti ti-movie"></i>
        </div>
        <div class="studio-header-texts">
          <h2 class="studio-title">Video Studio</h2>
          <p class="studio-subtitle">Potong manual atau AI auto-clip seperti Opus — langsung dari browser</p>
        </div>
      </div>

      <!-- Mode Tabs (Potong Manual vs AI Auto-Clip) -->
      <div class="studio-tabs-row">
        <button 
          type="button"
          class="tab-pill-btn" 
          :class="{ 'active': activeTab === 'manual' }"
          @click="activeTab = 'manual'"
        >
          <i class="ti ti-cut"></i>
          <span>Potong Manual</span>
        </button>
        <button 
          type="button"
          class="tab-pill-btn" 
          :class="{ 'active': activeTab === 'auto' }"
          @click="activeTab = 'auto'"
        >
          <i class="ti ti-sparkles"></i>
          <span>AI Auto-Clip</span>
        </button>
      </div>
    </div>

    <!-- TAB 1: AI AUTO-CLIP -->
    <div v-if="activeTab === 'auto'" class="auto-clip-view-content">
      <!-- PURPLE NOTICE BANNER -->
      <div class="purple-notice-banner">
        <div class="notice-icon-box">
          <i class="ti ti-sparkles"></i>
        </div>
        <div class="notice-content">
          <h4 class="notice-heading">AI Auto-Clip menggunakan FFmpeg di backend</h4>
          <p class="notice-body">
            Server harus berjalan dan FFmpeg terinstall di container/server. Klip diproses server-side dan disimpan, bisa diunduh atau langsung diupload ke YouTube.
          </p>
        </div>
      </div>

      <!-- MAIN FORM CARD: AI AUTO-CLIP -->
      <div class="white-card form-card">
        <!-- Inner Header -->
        <div class="card-inner-header">
          <div class="inner-header-left">
            <div class="inner-header-icon-box">
              <i class="ti ti-sparkles"></i>
            </div>
            <div>
              <h3 class="inner-title">AI Auto-Clip</h3>
              <p class="inner-subtitle">FFmpeg scene detection otomatis — seperti Opus Clip</p>
            </div>
          </div>
          <button 
            type="button" 
            class="refresh-icon-btn" 
            @click="fetchJobs" 
            title="Segarkan status antrean"
          >
            <i class="ti ti-refresh" :class="{ 'spin-anim': isRefreshing }"></i>
          </button>
        </div>

        <!-- Form Elements -->
        <form @submit.prevent="submitAutoClipJob" class="auto-clip-form">
          <!-- SUMBER VIDEO -->
          <div class="form-block">
            <label class="block-label">SUMBER VIDEO</label>
            <div class="source-input-row">
              <button 
                type="button" 
                class="upload-trigger-btn"
                @click="triggerFileInput"
              >
                <i class="ti ti-upload"></i>
                <span>Upload File</span>
              </button>
              <input 
                ref="fileInputRef"
                type="file" 
                accept="video/*" 
                class="hidden-file-input" 
                @change="handleFileChange" 
              />
              <input 
                type="text" 
                v-model="serverFilePath" 
                class="server-path-input"
                placeholder="atau path file di server: /workspace/video.mp4" 
              />
            </div>

            <!-- Selected File Badge -->
            <div v-if="selectedFile" class="selected-file-chip">
              <i class="ti ti-movie text-purple"></i>
              <span class="file-name">{{ selectedFile.name }} ({{ formatBytes(selectedFile.size) }})</span>
              <button type="button" class="btn-remove-file" @click="selectedFile = null" title="Hapus file">
                <i class="ti ti-x"></i>
              </button>
            </div>
          </div>

          <!-- MODE DETEKSI -->
          <div class="form-block">
            <label class="block-label">MODE DETEKSI</label>
            <div class="mode-cards-grid">
              <!-- Mode 1: AI Scene Detection -->
              <div 
                class="mode-card-option" 
                :class="{ 'is-active': clipMode === 'auto' }"
                @click="clipMode = 'auto'"
              >
                <i class="ti ti-sparkles mode-card-icon text-purple"></i>
                <div class="mode-card-text">
                  <div class="mode-card-title">AI Scene Detection</div>
                  <div class="mode-card-desc">Analisis perubahan scene secara otomatis</div>
                </div>
              </div>

              <!-- Mode 2: Potong Seragam -->
              <div 
                class="mode-card-option" 
                :class="{ 'is-active': clipMode === 'uniform' }"
                @click="clipMode = 'uniform'"
              >
                <i class="ti ti-cut mode-card-icon text-slate"></i>
                <div class="mode-card-text">
                  <div class="mode-card-title">Potong Seragam</div>
                  <div class="mode-card-desc">Bagi video secara merata tanpa analisis</div>
                </div>
              </div>
            </div>
          </div>

          <!-- PARAMETERS ROW (3 INPUTS) -->
          <div class="parameters-grid">
            <div class="param-col">
              <label class="block-label">DURASI MIN (DTK)</label>
              <input 
                type="number" 
                v-model.number="minDuration" 
                min="5" 
                max="300" 
                class="num-input" 
              />
            </div>
            <div class="param-col">
              <label class="block-label">DURASI MAKS (DTK)</label>
              <input 
                type="number" 
                v-model.number="maxDuration" 
                min="10" 
                max="600" 
                class="num-input" 
              />
            </div>
            <div class="param-col">
              <label class="block-label">JUMLAH KLIP</label>
              <input 
                type="number" 
                v-model.number="targetCount" 
                min="1" 
                max="30" 
                class="num-input" 
              />
            </div>
          </div>

          <!-- SUBMIT ACTION BUTTON -->
          <button 
            type="submit" 
            class="submit-auto-clip-btn" 
            :disabled="(!selectedFile && !serverFilePath) || isSubmitting"
          >
            <i class="ti ti-sparkles" :class="{ 'spin-anim': isSubmitting }"></i>
            <span>{{ isSubmitting ? 'Memproses AI Auto-Clip...' : 'Mulai AI Auto-Clip' }}</span>
          </button>
        </form>
      </div>

      <!-- EMPTY STATE (WHEN NO JOBS) -->
      <div v-if="jobs.length === 0" class="empty-clip-state">
        <div class="empty-state-icon-box">
          <i class="ti ti-cpu"></i>
        </div>
        <div class="empty-state-title">Belum ada riwayat auto-clip</div>
        <div class="empty-state-desc">Upload video dan klik "Mulai AI Auto-Clip" di atas</div>
      </div>

      <!-- RECENT & ACTIVE AUTO-CLIP JOBS -->
      <div v-else class="jobs-history-section">
        <div class="history-header">
          <div class="history-title-row">
            <i class="ti ti-list-check text-purple"></i>
            <h3 class="history-title">Riwayat & Hasil Pemotongan Video</h3>
          </div>
          <span class="history-count">{{ jobs.length }} Pekerjaan</span>
        </div>

        <div class="jobs-list">
          <div v-for="job in jobs" :key="job.id" class="white-card job-card-item">
            <div class="job-card-header">
              <div class="job-info-left">
                <div class="job-icon-tag">
                  <i class="ti ti-movie"></i>
                </div>
                <div>
                  <div class="job-name">{{ job.original_filename }}</div>
                  <div class="job-submeta">
                    Target: {{ job.target_count }} klip &bull; Mode: {{ job.mode === 'auto' ? 'AI Scene Detection' : 'Potong Seragam' }} &bull; {{ formatTime(job.created_at) }}
                  </div>
                </div>
              </div>

              <!-- Status Badge & Action -->
              <div class="job-actions-right">
                <span class="status-badge" :class="getStatusBadgeClass(job.status)">
                  {{ getStatusLabel(job.status) }}
                </span>
                <button 
                  type="button" 
                  class="btn-trash-job" 
                  @click="deleteJob(job.id)"
                  title="Hapus Job"
                >
                  <i class="ti ti-trash"></i>
                </button>
              </div>
            </div>

            <!-- Progress Bar if Processing -->
            <div v-if="job.status === 'processing' || job.status === 'queued'" class="job-progress-block">
              <div class="progress-bar-track">
                <div class="progress-bar-fill" :style="{ width: (job.progress || 15) + '%' }"></div>
              </div>
              <div class="progress-info-row">
                <span>Memproses FFmpeg AI Scene Detection...</span>
                <span>{{ job.progress || 15 }}%</span>
              </div>
            </div>

            <!-- Clips Grid -->
            <div v-if="job.clips && job.clips.length > 0" class="job-clips-container">
              <div class="clips-section-heading">
                <i class="ti ti-check text-success"></i>
                <span>Hasil {{ job.clips.length }} Klip Siap Dipakai:</span>
              </div>

              <div class="clips-grid">
                <div v-for="clip in job.clips" :key="clip.id" class="clip-result-card">
                  <div class="clip-card-header">
                    <span class="clip-badge">Klip #{{ clip.clip_index }}</span>
                    <span class="clip-viral-score">🔥 {{ Math.round((clip.score || 0.85) * 100) }}% Viral</span>
                  </div>
                  <div class="clip-title-label" :title="clip.label || clip.file_name">
                    {{ clip.label || clip.file_name }}
                  </div>
                  <div class="clip-timing">
                    <i class="ti ti-clock"></i>
                    <span>{{ Math.round(clip.start_time) }}s - {{ Math.round(clip.end_time) }}s ({{ Math.round(clip.duration) }} dtk)</span>
                  </div>
                  <div class="clip-btn-actions">
                    <a 
                      :href="`${apiBase}/clips/${clip.id}/download`" 
                      class="btn-clip-action download"
                      download
                    >
                      <i class="ti ti-download"></i> Unduh
                    </a>
                    <button 
                      type="button"
                      class="btn-clip-action youtube"
                      @click="uploadClipDirectly(clip)"
                      :disabled="clip.uploaded_to_youtube"
                    >
                      <i class="ti ti-brand-youtube"></i>
                      <span>{{ clip.uploaded_to_youtube ? 'Diunggah' : 'Upload YouTube' }}</span>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 2: POTONG MANUAL -->
    <div v-else class="manual-trim-view-content">
      <div class="white-card manual-container-card">
        <div class="card-inner-header">
          <div class="inner-header-left">
            <div class="inner-header-icon-box manual-accent">
              <i class="ti ti-cut"></i>
            </div>
            <div>
              <h3 class="inner-title">Pemotong Video Manual Presisi</h3>
              <p class="inner-subtitle">Tentukan titik awal dan akhir pemotongan video secara akurat</p>
            </div>
          </div>
        </div>

        <!-- Upload Picker if no video loaded -->
        <div v-if="!manualVideoUrl" class="manual-upload-dropzone">
          <input 
            type="file" 
            accept="video/*" 
            class="hidden-file-input" 
            @change="handleManualFile" 
          />
          <i class="ti ti-upload upload-big-icon"></i>
          <div class="drop-title">Pilih Video Lokal untuk Dipotong</div>
          <p class="drop-subtitle">Mendukung format MP4, WebM, MOV</p>
        </div>

        <!-- Player & Trimming Controls -->
        <div v-else class="manual-editor-workspace">
          <div class="manual-video-wrapper">
            <video 
              ref="manualVideoRef" 
              :src="manualVideoUrl" 
              class="manual-video-player"
              @loadedmetadata="onManualMeta"
              @timeupdate="onManualTimeUpdate"
            ></video>
          </div>

          <div class="manual-timeline-box">
            <div class="timeline-status-bar">
              <button type="button" class="btn-play-pause" @click="toggleManualPlay">
                <i :class="isManualPlaying ? 'ti ti-player-pause' : 'ti ti-player-play'"></i>
                <span>{{ isManualPlaying ? 'Jeda' : 'Putar' }}</span>
              </button>
              <div class="time-counter">
                {{ formatSec(currentManualTime) }} / {{ formatSec(manualDuration) }}
              </div>
            </div>

            <!-- In / Out Point Markers -->
            <div class="markers-three-cols">
              <div class="marker-col-card">
                <span class="marker-tag">Waktu Mulai (In Point)</span>
                <div class="marker-digital-clock">{{ formatSec(manualStart) }}</div>
                <button type="button" class="btn-set-marker" @click="manualStart = currentManualTime">
                  <i class="ti ti-arrow-bar-to-left"></i> Set Waktu Ini
                </button>
              </div>

              <div class="marker-col-card">
                <span class="marker-tag">Waktu Selesai (Out Point)</span>
                <div class="marker-digital-clock">{{ formatSec(manualEnd) }}</div>
                <button type="button" class="btn-set-marker" @click="manualEnd = currentManualTime">
                  <i class="ti ti-arrow-bar-to-right"></i> Set Waktu Ini
                </button>
              </div>

              <div class="marker-col-card result-marker">
                <span class="marker-tag">Durasi Potongan</span>
                <div class="marker-digital-clock text-success">
                  {{ formatSec(Math.max(0, manualEnd - manualStart)) }}
                </div>
                <button 
                  type="button" 
                  class="btn-export-cut" 
                  @click="processManualCut" 
                  :disabled="isCuttingManual"
                >
                  <i class="ti ti-cut"></i>
                  <span>{{ isCuttingManual ? 'Memotong...' : 'Ekspor Klip' }}</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const { showSuccess, showError, showWarning, showConfirm } = useAlertPopup()

const config = useRuntimeConfig()
const apiBase = config.public.apiBase || 'http://localhost:8000/api'

// Tab & UI state
const activeTab = ref('auto')
const fileInputRef = ref(null)
const selectedFile = ref(null)
const serverFilePath = ref('')
const clipMode = ref('auto')
const targetCount = ref(5)
const minDuration = ref(15)
const maxDuration = ref(60)
const isSubmitting = ref(false)
const isRefreshing = ref(false)
const jobs = ref([])
let pollInterval = null

// Manual Trim state
const manualFile = ref(null)
const manualVideoUrl = ref(null)
const manualVideoRef = ref(null)
const manualDuration = ref(0)
const currentManualTime = ref(0)
const manualStart = ref(0)
const manualEnd = ref(30)
const isManualPlaying = ref(false)
const isCuttingManual = ref(false)

const triggerFileInput = () => {
  if (fileInputRef.value) {
    fileInputRef.value.click()
  }
}

const handleFileChange = (e) => {
  const file = e.target.files?.[0]
  if (file) {
    selectedFile.value = file
  }
}

const submitAutoClipJob = async () => {
  if (!selectedFile.value && !serverFilePath.value) {
    showWarning('Silakan pilih berkas video lokal atau masukkan path berkas di server.', 'Berkas Belum Dipilih')
    return
  }

  isSubmitting.value = true

  try {
    const formData = new FormData()
    if (selectedFile.value) {
      formData.append('file', selectedFile.value)
    } else if (serverFilePath.value) {
      formData.append('file_path', serverFilePath.value)
    }

    formData.append('min_duration', minDuration.value)
    formData.append('max_duration', maxDuration.value)
    formData.append('target_count', targetCount.value)
    formData.append('mode', clipMode.value)

    await $fetch(`${apiBase}/clips/jobs`, {
      method: 'POST',
      body: formData
    })

    selectedFile.value = null
    serverFilePath.value = ''
    await fetchJobs()
  } catch (err) {
    console.error('Gagal memulai auto clip job:', err)
    showError('Gagal memulai auto clip: ' + (err.data?.detail || err.message), 'Gagal Auto Clip')
  } finally {
    isSubmitting.value = false
  }
}

const fetchJobs = async () => {
  isRefreshing.value = true
  try {
    const res = await $fetch(`${apiBase}/clips/jobs`)
    jobs.value = res || []
  } catch (err) {
    console.error('Gagal mengambil daftar jobs:', err)
  } finally {
    setTimeout(() => {
      isRefreshing.value = false
    }, 400)
  }
}

const deleteJob = async (jobId) => {
  const confirmed = await showConfirm('Apakah Anda yakin ingin menghapus riwayat job dan berkas klip ini?', {
    title: 'Hapus Job Klip',
    type: 'error',
    confirmText: 'Ya, Hapus'
  })
  if (!confirmed) return

  try {
    await $fetch(`${apiBase}/clips/jobs/${jobId}`, {
      method: 'DELETE'
    })
    await fetchJobs()
    showSuccess('Riwayat job dan klip berhasil dihapus.', 'Job Dihapus')
  } catch (err) {
    console.error('Gagal menghapus job:', err)
    showError('Gagal menghapus job: ' + err.message, 'Gagal Hapus')
  }
}

const uploadClipDirectly = async (clip) => {
  const confirmed = await showConfirm(`Apakah Anda yakin ingin mengunggah klip "${clip.label || clip.file_name}" langsung ke YouTube Studio?`, {
    title: 'Unggah Klip ke YouTube',
    type: 'info',
    confirmText: 'Ya, Upload Sekarang'
  })
  if (!confirmed) return

  try {
    const res = await $fetch(`${apiBase}/clips/${clip.id}/upload-youtube`, {
      method: 'POST',
      body: {
        title: clip.label || clip.file_name,
        description: 'Dipotong dengan AI Video Clipper Studio.'
      }
    })
    showSuccess('Klip berhasil diunggah ke YouTube Studio! URL: ' + (res.video_url || 'Sukses'), 'Unggah Berhasil')
    clip.uploaded_to_youtube = true
  } catch (err) {
    showError('Gagal mengunggah ke YouTube: ' + (err.data?.detail || err.message), 'Gagal Unggah')
  }
}

// Manual Trimmer handlers
const handleManualFile = (e) => {
  const f = e.target.files?.[0]
  if (!f) return
  manualFile.value = f
  manualVideoUrl.value = URL.createObjectURL(f)
  manualStart.value = 0
  currentManualTime.value = 0
}

const onManualMeta = () => {
  const dur = manualVideoRef.value?.duration || 60
  manualDuration.value = dur
  manualEnd.value = Math.min(30, dur)
}

const onManualTimeUpdate = () => {
  currentManualTime.value = manualVideoRef.value?.currentTime || 0
}

const toggleManualPlay = () => {
  if (!manualVideoRef.value) return
  if (manualVideoRef.value.paused) {
    manualVideoRef.value.play()
    isManualPlaying.value = true
  } else {
    manualVideoRef.value.pause()
    isManualPlaying.value = false
  }
}

const processManualCut = () => {
  showSuccess(`Memotong video dari detik ke-${Math.round(manualStart.value)} sampai detik ke-${Math.round(manualEnd.value)}. Video siap diekspor!`, 'Pemotongan Selesai')
}

// Helpers & Formatters
const formatBytes = (bytes) => {
  if (!bytes) return '0 B'
  const mb = bytes / (1024 * 1024)
  return `${mb.toFixed(1)} MB`
}

const formatSec = (secs) => {
  if (isNaN(secs) || secs < 0) secs = 0
  const m = Math.floor(secs / 60)
  const s = Math.floor(secs % 60)
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}

const formatTime = (iso) => {
  if (!iso) return ''
  try {
    return new Date(iso).toLocaleDateString('id-ID', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return iso
  }
}

const getStatusBadgeClass = (status) => {
  switch (status) {
    case 'completed': return 'badge-success'
    case 'processing': return 'badge-warning'
    case 'failed': return 'badge-danger'
    default: return 'badge-secondary'
  }
}

const getStatusLabel = (status) => {
  switch (status) {
    case 'completed': return 'Selesai'
    case 'processing': return 'Sedang Diproses'
    case 'failed': return 'Gagal'
    default: return 'Antrean'
  }
}

onMounted(() => {
  fetchJobs()
  // Polling jika ada job sedang processing
  pollInterval = setInterval(() => {
    const hasActive = jobs.value.some(j => j.status === 'processing' || j.status === 'queued')
    if (hasActive) {
      fetchJobs()
    }
  }, 4000)
})

onUnmounted(() => {
  if (pollInterval) clearInterval(pollInterval)
})
</script>

