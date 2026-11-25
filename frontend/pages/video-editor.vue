<template>
  <div>
    <!-- Page Header Bar -->
    <div class="page-header-bar">
      <div class="page-header-left">
        <h1 class="page-title">Video Editor & AI Clipper</h1>
      </div>
      <div class="page-header-right">
        <ul class="breadcrumb-style">
          <li class="bc-item"><a href="/" class="bc-link">Project YOU</a></li>
          <li class="bc-item bc-current">AI Clipper</li>
        </ul>
      </div>
    </div>

    <!-- Alert Status -->
    <div v-if="alertMessage" :class="alertSuccess ? 'bg-label-success' : 'bg-label-danger'" style="padding: 12px 16px; border-radius: 8px; margin-bottom: 20px;">
      <i :class="alertSuccess ? 'ti ti-check' : 'ti ti-alert-triangle'"></i> {{ alertMessage }}
    </div>

    <!-- Layout 2 Kolom: Kiri Video Player & Trimmer, Kanan Video Library & AI Clips -->
    <div class="grid-cols-2" style="align-items: start;">
      <!-- Kolom Kiri: Player & Trimmer -->
      <div>
        <!-- Area Pemutar Video -->
        <div class="card" style="margin-bottom: 20px;">
          <div class="card-header">
            <span>{{ activeVideo ? activeVideo.title : 'Pilih Video dari Pustaka' }}</span>
            <span v-if="activeVideo" class="badge bg-label-primary">
              {{ activeVideo.duration_seconds }}s | {{ activeVideo.file_size_mb }} MB
            </span>
          </div>
          <div class="card-body" style="padding: 14px;">
            <div v-if="activeVideo" class="video-preview-box">
              <video 
                ref="videoPlayer" 
                :src="`${backendBase}${activeVideo.file_url}`" 
                controls 
                style="width: 100%; height: 100%; border-radius: 8px;"
                @timeupdate="onTimeUpdate"
                @loadedmetadata="onLoadedMetadata"
              ></video>
            </div>
            <div v-else style="background: var(--bg-body); border: 2px dashed var(--border-color); border-radius: 12px; padding: 50px 20px; text-align: center;">
              <i class="ti ti-movie" style="font-size: 48px; color: var(--text-gray); display: block; margin-bottom: 12px;"></i>
              <div style="font-weight: 700; font-size: 15px; margin-bottom: 6px;">Belum Ada Video Dipilih</div>
              <p style="font-size: 13px; color: var(--text-gray); margin-bottom: 16px;">
                Unggah video baru atau pilih video yang sudah ada di panel sebelah kanan.
              </p>
            </div>
          </div>
        </div>

        <!-- Panel Pemotong (Trimmer) & AI Auto-Clipper -->
        <div v-if="activeVideo" class="card">
          <div class="card-header">
            <span>✂️ Kontrol Pemotongan & AI Clipper</span>
            <button 
              class="btn btn-primary" 
              style="background: linear-gradient(135deg, #3b9d82, #163832); border: none;"
              @click="runAiClipper" 
              :disabled="isClipping"
            >
              <i class="ti ti-sparkles"></i> 
              {{ isClipping ? 'AI Sedang Menganalisis...' : 'Jalankan AI Auto-Clipper' }}
            </button>
          </div>
          <div class="card-body">
            <p style="font-size: 13px; color: var(--text-gray); margin-top: 0;">
              Tentukan rentang detik untuk memotong klip secara manual, atau klik <strong>AI Auto-Clipper</strong> untuk mendeteksi momen viral otomatis.
            </p>

            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 16px;">
              <div class="form-group" style="margin-bottom: 0;">
                <label class="form-label">Waktu Mulai (Detik): {{ trimForm.start_time }}s</label>
                <input 
                  type="range" 
                  min="0" 
                  :max="videoDuration || 100" 
                  step="0.5" 
                  v-model.number="trimForm.start_time" 
                  class="form-control" 
                  style="padding: 4px;"
                />
              </div>

              <div class="form-group" style="margin-bottom: 0;">
                <label class="form-label">Waktu Selesai (Detik): {{ trimForm.end_time }}s</label>
                <input 
                  type="range" 
                  :min="trimForm.start_time" 
                  :max="videoDuration || 100" 
                  step="0.5" 
                  v-model.number="trimForm.end_time" 
                  class="form-control" 
                  style="padding: 4px;"
                />
              </div>
            </div>

            <div class="form-group">
              <label class="form-label">Judul Klip Hasil Potongan</label>
              <input 
                type="text" 
                v-model="trimForm.title" 
                class="form-control" 
                placeholder="Contoh: Highlight Menarik Part 1" 
              />
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span class="badge bg-label-info">
                Durasi Klip: {{ Math.max(0, trimForm.end_time - trimForm.start_time).toFixed(1) }} Detik
              </span>
              <button class="btn btn-secondary" @click="handleManualTrim" :disabled="isTrimming">
                <i class="ti ti-cut"></i> {{ isTrimming ? 'Memotong...' : 'Potong Klip Ini' }}
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Kolom Kanan: Pustaka Video & Galeri Klip AI -->
      <div>
        <!-- Upload Form -->
        <div class="card" style="margin-bottom: 20px;">
          <div class="card-header">
            <span>+ Unggah Video Baru</span>
          </div>
          <div class="card-body">
            <form @submit.prevent="handleUpload">
              <div class="form-group">
                <label class="form-label">Judul Video</label>
                <input type="text" v-model="uploadTitle" class="form-control" placeholder="Judul video untuk studio" required />
              </div>
              <div class="form-group">
                <label class="form-label">Pilih Berkas Video (MP4 / WebM / MKV)</label>
                <input type="file" ref="fileInput" accept="video/*" class="form-control" required />
              </div>
              <button type="submit" class="btn btn-primary" style="width: 100%;" :disabled="isUploading">
                <i class="ti ti-upload"></i> {{ isUploading ? 'Mengunggah...' : 'Unggah Video' }}
              </button>
            </form>
          </div>
        </div>

        <!-- Daftar Pustaka Video -->
        <div class="card" style="margin-bottom: 20px;">
          <div class="card-header">
            <span>Pustaka Video Anda ({{ videoList.length }})</span>
          </div>
          <div class="card-body" style="padding: 10px;">
            <div v-if="videoList.length === 0" style="text-align: center; padding: 20px; color: var(--text-gray);">
              Belum ada video di pustaka.
            </div>
            <div 
              v-for="v in videoList" 
              :key="v.id" 
              style="padding: 12px; border-radius: 8px; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: center; cursor: pointer; transition: background 0.2s;"
              :style="activeVideo?.id === v.id ? 'background: var(--sb-primary-light); border: 1px solid var(--primary);' : 'background: var(--bg-body);'"
              @click="selectVideo(v)"
            >
              <div>
                <div style="font-weight: 700; color: var(--text-dark); font-size: 13.5px;">{{ v.title }}</div>
                <div style="font-size: 11.5px; color: var(--text-gray); margin-top: 2px;">
                  {{ v.duration_seconds }}s | {{ v.file_size_mb }} MB | {{ v.clips_count || 0 }} Klip
                </div>
              </div>
              <button class="btn btn-outline-primary" style="font-size: 12px; padding: 4px 10px;">
                Buka
              </button>
            </div>
          </div>
        </div>

        <!-- Hasil Klip AI & Manual -->
        <div v-if="activeVideo" class="card">
          <div class="card-header">
            <span>🔥 Hasil AI Clips & Potongan ({{ clipsList.length }})</span>
          </div>
          <div class="card-body" style="padding: 12px;">
            <div v-if="clipsList.length === 0" style="text-align: center; padding: 20px; color: var(--text-gray); font-size: 13px;">
              Belum ada klip yang dipotong dari video ini. Klik "Jalankan AI Auto-Clipper" untuk membuat otomatis!
            </div>
            <div 
              v-for="c in clipsList" 
              :key="c.id" 
              style="padding: 14px; background: var(--bg-body); border-radius: 10px; margin-bottom: 12px; border-left: 4px solid var(--primary);"
            >
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                <span style="font-weight: 700; font-size: 13.5px; color: var(--text-dark);">{{ c.title }}</span>
                <span class="badge bg-label-success">Score: {{ c.virality_score }}% 🔥</span>
              </div>
              <p style="font-size: 12px; color: var(--text-gray); margin: 0 0 10px;">
                {{ c.summary }} (Durasi: {{ c.duration }}s)
              </p>
              <div style="display: flex; gap: 8px;">
                <NuxtLink 
                  :to="`/youtube?title=${encodeURIComponent(c.title)}`" 
                  class="btn btn-secondary" 
                  style="font-size: 11px; padding: 4px 8px; color: #ef4444;"
                >
                  <i class="ti ti-brand-youtube"></i> Kirim ke YouTube
                </NuxtLink>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const { apiFetch, backendBase } = useApi()
const { showSuccess, showError } = useAlertPopup()

const videoList = ref([])
const activeVideo = ref(null)
const clipsList = ref([])
const videoDuration = ref(60)

const uploadTitle = ref('')
const fileInput = ref(null)
const videoPlayer = ref(null)

const isUploading = ref(false)
const isTrimming = ref(false)
const isClipping = ref(false)

const alertMessage = ref('')
const alertSuccess = ref(true)

const trimForm = reactive({
  start_time: 0,
  end_time: 30,
  title: 'Cuplikan Klip Menarik'
})

const showAlert = (msg, success = true) => {
  if (success) {
    showSuccess(msg, 'Editor Video')
  } else {
    showError(msg, 'Terjadi Kesalahan')
  }
}

const loadVideos = async () => {
  try {
    const res = await apiFetch('/videos')
    videoList.value = res
    if (res.length > 0 && !activeVideo.value) {
      selectVideo(res[0])
    }
  } catch (err) {
    console.error(err)
  }
}

const selectVideo = async (video) => {
  activeVideo.value = video
  videoDuration.value = video.duration_seconds || 60
  trimForm.start_time = 0
  trimForm.end_time = Math.min(30, videoDuration.value)
  trimForm.title = `Klip dari ${video.title}`
  await loadClips(video.id)
}

const loadClips = async (videoId) => {
  try {
    const clips = await apiFetch(`/videos/${videoId}/clips`)
    clipsList.value = clips
  } catch (err) {
    console.error(err)
  }
}

const onTimeUpdate = () => {
  // bisa digunakan untuk sinkronisasi scrubber
}

const onLoadedMetadata = () => {
  if (videoPlayer.value && videoPlayer.value.duration) {
    videoDuration.value = Math.round(videoPlayer.value.duration)
    if (trimForm.end_time > videoDuration.value) {
      trimForm.end_time = videoDuration.value
    }
  }
}

const handleUpload = async () => {
  const file = fileInput.value?.files?.[0]
  if (!file) return

  isUploading.value = true
  const formData = new FormData()
  formData.append('file', file)
  formData.append('title', uploadTitle.value)

  try {
    const res = await apiFetch('/videos/upload', {
      method: 'POST',
      body: formData
    })
    showAlert('Video berhasil diunggah ke studio!')
    uploadTitle.value = ''
    if (fileInput.value) fileInput.value.value = ''
    await loadVideos()
    if (res?.video) {
      selectVideo(res.video)
    }
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal mengunggah video', false)
  } finally {
    isUploading.value = false
  }
}

const handleManualTrim = async () => {
  if (!activeVideo.value) return
  isTrimming.value = true
  try {
    await apiFetch(`/videos/${activeVideo.value.id}/trim`, {
      method: 'POST',
      body: {
        start_time: trimForm.start_time,
        end_time: trimForm.end_time,
        title: trimForm.title
      }
    })
    showAlert('Klip video berhasil dipotong!')
    await loadClips(activeVideo.value.id)
    await loadVideos()
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal memotong klip', false)
  } finally {
    isTrimming.value = false
  }
}

const runAiClipper = async () => {
  if (!activeVideo.value) return
  isClipping.value = true
  try {
    const res = await apiFetch(`/videos/${activeVideo.value.id}/ai-clip`, {
      method: 'POST'
    })
    showAlert(res.message || 'AI Clipper berhasil memproduksi klip viral!')
    await loadClips(activeVideo.value.id)
    await loadVideos()
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal menjalankan AI Clipper', false)
  } finally {
    isClipping.value = false
  }
}

onMounted(() => {
  loadVideos()
})
</script>
