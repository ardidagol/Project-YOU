<template>
  <div v-if="show" class="youtube-studio-page yt-scheduler-modal-scope">
    <div class="modal-backdrop" style="z-index: 1050;" @click.self="$emit('close')">
      <div class="modal-box" style="max-width: 920px; width: 96%; max-height: 92vh; overflow-y: auto; padding: 20px 24px;">
        <div class="modal-header" style="margin-bottom: 14px; padding-bottom: 12px; border-bottom: 1px solid #e2e8f0;">
          <h3 class="modal-title" style="display: flex; align-items: center; gap: 8px; margin: 0;">
            <span class="yt-badge-icon" style="width: 30px; height: 30px; border-radius: 8px; background: #fee2e2; color: #ef4444; display: inline-flex; align-items: center; justify-content: center;">
              <i class="ti ti-calendar-event"></i>
            </span>
            <span>{{ isEditing ? 'Edit Setup Scheduler YouTube' : 'Buat Profil Scheduler YouTube Baru' }}</span>
          </h3>
          <button type="button" class="btn-close" @click="$emit('close')">&times;</button>
        </div>

        <form @submit.prevent="saveWithConfirm" style="display: flex; flex-direction: column; gap: 16px;">
          <!-- Row 1: Nama Profil, Toggle Aktif, Folder + Browse -->
          <div class="scheduler-option-box">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
              <div style="flex: 1; min-width: 240px;">
                <label class="meta-field-label">Nama Profil / Akun Channel YouTube <span class="text-danger">*</span></label>
                <input type="text" v-model="form.title" required placeholder="Misal: Misteri Receh / Ride Berbisik / Folder ROGER" class="meta-text-input" />
              </div>
              <div class="card-header-action" style="padding-top: 18px;">
                <span class="action-label-text">Status Scheduler:</span>
                <label class="yt-switch">
                  <input type="checkbox" v-model="form.enabled" />
                  <span class="yt-slider"></span>
                </label>
                <span style="font-size: 12px; font-weight: 700;" :style="{ color: form.enabled ? '#10b981' : '#64748b' }">
                  {{ form.enabled ? 'AKTIF' : 'NONAKTIF' }}
                </span>
              </div>
            </div>

            <div class="meta-field-group" style="margin-top: 4px;">
              <label class="meta-field-label">Path Direktori Folder Rekaman (Linux / Docker) <span class="text-danger">*</span></label>
              <div class="input-action-row">
                <input type="text" v-model="form.folder" required placeholder="/media/youtube/ROGER" class="meta-text-input" />
                <button type="button" class="btn-hero-guide" style="white-space: nowrap;" @click="openInlineFolderBrowser(form.folder)">
                  <i class="ti ti-folder-search"></i> Pilih Folder Linux / Server
                </button>
              </div>
            </div>
          </div>

          <!-- Inline Mini Folder Browser (jika dibuka) -->
          <div v-if="browser.show" class="scheduler-option-box" style="background: rgba(59, 157, 130, 0.05); border-color: rgba(59, 157, 130, 0.35);">
            <div style="display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap;">
              <strong style="font-size: 12.5px;"><i class="ti ti-folders text-primary"></i> Jelajah Folder Server</strong>
              <button type="button" class="btn-hero-guide" style="padding: 3px 10px; font-size: 11px;" @click="browser.show = false">Tutup</button>
            </div>
            <div v-if="browser.roots.length" style="display: flex; gap: 6px; flex-wrap: wrap;">
              <button v-for="r in browser.roots" :key="r.path" type="button" class="limit-pill-btn" :class="{ 'is-active': browser.current_path === r.path }" @click="openInlineFolderBrowser(r.path)">
                {{ r.label }}
              </button>
            </div>
            <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
              <button type="button" class="btn-hero-guide" style="padding: 4px 10px; font-size: 12px;" :disabled="!browser.parent_path || browser.loading" @click="openInlineFolderBrowser(browser.parent_path)">
                <i class="ti ti-arrow-up"></i> Naik
              </button>
              <code style="flex: 1; font-size: 12px; word-break: break-all;">{{ browser.current_path }}</code>
              <span class="status-tag tag-success" style="font-size: 11px;">{{ browser.video_count }} video</span>
              <button type="button" class="btn-scan-action" style="padding: 5px 12px; font-size: 12px;" @click="applyBrowsedFolder">
                <i class="ti ti-check"></i> Pakai Folder Ini
              </button>
            </div>
            <div style="max-height: 150px; overflow-y: auto; display: flex; flex-wrap: wrap; gap: 6px;">
              <button v-for="sub in browser.folders" :key="sub.path" type="button" class="limit-pill-btn" @click="openInlineFolderBrowser(sub.path)">
                <i class="ti ti-folder text-warning"></i> {{ sub.name }}
              </button>
              <span v-if="!browser.loading && browser.folders.length === 0" style="font-size: 12px; color: #64748b;">Tidak ada subfolder lagi.</span>
            </div>
          </div>

          <!-- Row 2: 2-Column Schedule Layout ("RUN THE JOB..." + Dynamic Mode Panel) -->
          <div class="schedule-two-col-grid">
            <div class="run-job-container">
              <div class="run-job-header">
                <span>RUN THE JOB...</span>
                <span class="run-job-badge-pill">Pilih 1 Mode</span>
              </div>
              <div class="job-modes-list">
                <label class="job-mode-card" :class="{ 'is-active': form.mode === 'asap' }" @click="form.mode = 'asap'">
                  <input type="radio" value="asap" :checked="form.mode === 'asap'" class="job-mode-radio" />
                  <div class="job-mode-body">
                    <div class="job-mode-title-row"><span class="job-mode-name">As Soon as Possible</span></div>
                    <p class="job-mode-desc">Upload otomatis begitu ada video baru di folder.</p>
                  </div>
                </label>

                <label class="job-mode-card" :class="{ 'is-active': form.mode === 'specific_days' }" @click="form.mode = 'specific_days'">
                  <input type="radio" value="specific_days" :checked="form.mode === 'specific_days'" class="job-mode-radio" />
                  <div class="job-mode-body">
                    <div class="job-mode-title-row">
                      <span class="job-mode-name">On Specific Days</span>
                      <span class="badge-subtle-red">Jadwal Rutin</span>
                    </div>
                    <p class="job-mode-desc">Jadwal teratur pada hari &amp; jam upload pilihan Anda.</p>
                  </div>
                </label>

                <label class="job-mode-card" :class="{ 'is-active': form.mode === 'periodically' }" @click="form.mode = 'periodically'">
                  <input type="radio" value="periodically" :checked="form.mode === 'periodically'" class="job-mode-radio" />
                  <div class="job-mode-body">
                    <div class="job-mode-title-row"><span class="job-mode-name">Periodically</span></div>
                    <p class="job-mode-desc">Periksa folder berkala tiap interval menit / jam.</p>
                  </div>
                </label>
              </div>
            </div>

            <div class="schedule-mode-dynamic-panel">
              <div v-if="form.mode === 'asap'" class="mode-panel-box mode-asap-box">
                <div class="asap-title-row">
                  <i class="ti ti-bolt text-emerald" style="font-size: 1.15rem;"></i>
                  <span class="asap-title-text">Mode Aktif: As Soon as Possible</span>
                </div>
                <p class="asap-desc-text">Setiap kali file video baru masuk ke folder profil ini, sistem langsung mengunggahnya sesuai kuota harian.</p>
              </div>

              <div v-if="form.mode === 'specific_days'" class="mode-panel-box mode-days-box">
                <div class="days-section">
                  <div class="days-header-row">
                    <span class="section-label-bold">Hari Aktif:</span>
                    <div class="quick-days-actions">
                      <button type="button" class="btn-quick-day" @click="form.active_days = ['Mon','Tue','Wed','Thu','Fri']">Sen-Jum</button>
                      <span class="quick-sep">&bull;</span>
                      <button type="button" class="btn-quick-day" @click="form.active_days = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat']">Setiap Hari</button>
                    </div>
                  </div>
                  <div class="days-buttons-grid">
                    <button
                      v-for="d in daysList"
                      :key="d.key"
                      type="button"
                      class="day-toggle-btn"
                      :class="{ 'is-active': form.active_days.includes(d.key) }"
                      @click="toggleDay(d.key)"
                    >
                      <span class="day-letter">{{ d.letter }}</span>
                      <span class="day-name">{{ d.label }}</span>
                    </button>
                  </div>
                </div>

                <div class="frequency-section">
                  <div class="days-header-row" style="margin-bottom: 6px;">
                    <span class="section-label-bold">Jam Upload ({{ form.upload_times.length }}/10):</span>
                    <select v-model="form.timezone_offset" class="form-select" style="width: auto; padding: 3px 8px; font-size: 12px;">
                      <option value="7">WIB (UTC+7)</option>
                      <option value="8">WITA (UTC+8)</option>
                      <option value="9">WIT (UTC+9)</option>
                      <option value="0">UTC (UTC+0)</option>
                    </select>
                  </div>
                  <div style="display: flex; gap: 6px; align-items: center; flex-wrap: wrap;">
                    <input type="time" v-model="newTimeInput" class="meta-text-input" style="width: 128px; padding: 5px 8px;" />
                    <button type="button" class="btn-scan-action" style="padding: 5px 10px; font-size: 12px;" :disabled="form.upload_times.length >= 10" @click="addTimeSlot">
                      <i class="ti ti-plus"></i> Tambah
                    </button>
                  </div>
                  <div style="display: flex; gap: 6px; flex-wrap: wrap; margin-top: 6px;">
                    <span v-for="t in form.upload_times" :key="t" class="status-tag tag-success" style="display: inline-flex; align-items: center; gap: 5px; padding: 3px 8px; font-size: 11.5px;">
                      <b>{{ t }}</b>
                      <button type="button" @click="form.upload_times = form.upload_times.filter(x => x !== t)" style="background:none;border:none;color:inherit;cursor:pointer;font-weight:700;">&times;</button>
                    </span>
                  </div>
                </div>
              </div>

              <div v-if="form.mode === 'periodically'" class="mode-panel-box mode-periodic-box">
                <div class="section-label-bold">Periksa Folder Setiap:</div>
                <div class="interval-input-row">
                  <input type="number" v-model.number="intervalVal" min="1" max="1440" class="interval-number-input" />
                  <select v-model="intervalUnit" class="form-select" style="width: auto;">
                    <option value="minutes">Menit</option>
                    <option value="hours">Jam</option>
                  </select>
                </div>
                <div class="quick-pills-wrap">
                  <button type="button" class="quick-minute-pill" @click="setIntervalPreset(30, 'minutes')">30 Menit</button>
                  <button type="button" class="quick-minute-pill" @click="setIntervalPreset(1, 'hours')">1 Jam</button>
                  <button type="button" class="quick-minute-pill" @click="setIntervalPreset(2, 'hours')">2 Jam</button>
                  <button type="button" class="quick-minute-pill" @click="setIntervalPreset(4, 'hours')">4 Jam</button>
                </div>
              </div>
            </div>
          </div>

          <!-- Row 3: 2x2 Options Grid (Kuota, Visibilitas, Thumbnail, Auto-Hapus 7 Hari) -->
          <div class="scheduler-options-grid" style="margin-top: 0;">
            <div class="scheduler-option-box">
              <div>
                <div class="card-title-text" style="font-size: 0.8125rem;">Batas Maksimal Upload Per Hari (1–10x)</div>
                <div class="card-sub-text">Pilih batas harian atau Tanpa Batas.</div>
              </div>
              <div class="limit-pills-row">
                <input
                  type="number"
                  v-model.number="customDailyNum"
                  min="1"
                  max="10"
                  class="meta-text-input"
                  style="width: 68px; padding: 5px 8px; text-align: center; font-weight: 700;"
                  @input="applyDailyInput"
                />
                <button v-for="p in ['1','2','5','10','unlimited']" :key="p" type="button" class="limit-pill-btn" :class="{ 'is-active': form.daily_limit === p }" @click="selectDailyPreset(p)">
                  {{ p === 'unlimited' ? 'Tanpa Batas' : `${p}x` }}
                </button>
              </div>
            </div>

            <div class="scheduler-option-box">
              <div>
                <div class="card-title-text" style="font-size: 0.8125rem;">Visibilitas Video di YouTube</div>
                <div class="card-sub-text">Status privasi video saat diunggah scheduler.</div>
              </div>
              <div class="limit-pills-row">
                <button type="button" class="limit-pill-btn" :class="{ 'is-active': form.privacy === 'public' }" @click="form.privacy = 'public'">🌐 Public</button>
                <button type="button" class="limit-pill-btn" :class="{ 'is-active': form.privacy === 'unlisted' }" @click="form.privacy = 'unlisted'">🔗 Unlisted</button>
                <button type="button" class="limit-pill-btn" :class="{ 'is-active': form.privacy === 'private' }" @click="form.privacy = 'private'">🔒 Private</button>
              </div>
            </div>

            <div class="scheduler-option-box">
              <div>
                <div class="card-title-text" style="font-size: 0.8125rem;">Mode Thumbnail Otomatis</div>
                <div class="card-sub-text">Prioritas utama: gambar sidecar bernama sama di folder.</div>
              </div>
              <div class="limit-pills-row">
                <button type="button" class="limit-pill-btn" :class="{ 'is-active': form.thumbnail_mode === 'auto_frame' }" @click="form.thumbnail_mode = 'auto_frame'">🎞️ Auto-Frame</button>
                <button type="button" class="limit-pill-btn" :class="{ 'is-active': form.thumbnail_mode === 'custom_default' }" @click="form.thumbnail_mode = 'custom_default'">🖼️ Default Server</button>
                <button type="button" class="limit-pill-btn" :class="{ 'is-active': form.thumbnail_mode === 'none' }" @click="form.thumbnail_mode = 'none'">⚪ YouTube</button>
              </div>
            </div>

            <div class="scheduler-option-box is-danger-subtle">
              <div>
                <div class="card-title-text" style="font-size: 0.8125rem;"><i class="ti ti-trash-x text-danger"></i> Auto-Hapus File Sudah Upload &amp; Sapu Duplikat</div>
                <div class="card-sub-text">Hapus file disk setelah N hari; log DB tetap permanen agar duplikat tersapu.</div>
              </div>
              <div class="limit-pills-row">
                <input type="number" v-model.number="form.auto_delete_days" min="0" max="365" class="meta-text-input" style="width: 68px; padding: 5px 8px; text-align: center; font-weight: 700;" />
                <button type="button" class="limit-pill-btn" :class="{ 'is-active': form.auto_delete_days === 7 }" @click="form.auto_delete_days = 7">7 Hari</button>
                <button type="button" class="limit-pill-btn" :class="{ 'is-active': form.auto_delete_days === 14 }" @click="form.auto_delete_days = 14">14 Hari</button>
                <button type="button" class="limit-pill-btn" :class="{ 'is-active': form.auto_delete_days === 0 }" @click="form.auto_delete_days = 0">Off</button>
              </div>
            </div>
          </div>

          <!-- Row 4: Tema/Niche, Kategori, Mode Judul AI, Format Judul, Deskripsi, Tags & Custom Token -->
          <div class="scheduler-option-box" style="gap: 14px; padding: 16px 18px;">
            <div style="border-bottom: 1px dashed #cbd5e1; padding-bottom: 8px;">
              <div class="card-title-text" style="font-size: 0.875rem;">
                <i class="ti ti-sparkles text-primary"></i> Pengaturan Tema, Kategori, Judul AI &amp; Metadata Template
              </div>
              <div class="card-sub-text">Atur topik konten, format judul, deskripsi, dan daftar tags khusus profil scheduler ini.</div>
            </div>

            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px;">
              <div class="meta-field-group">
                <label class="meta-field-label">Tema / Niche Konten</label>
                <select v-model="form.niche" class="form-select" style="width: 100%; padding: 8px 10px;" @change="onNicheChange">
                  <option v-for="n in niches" :key="n.key" :value="n.key">{{ n.label }} ({{ n.sample_channels }})</option>
                </select>
              </div>
              <div class="meta-field-group">
                <label class="meta-field-label">Kategori Resmi YouTube</label>
                <select v-model="form.category" class="form-select" style="width: 100%; padding: 8px 10px;">
                  <option v-for="cat in categories" :key="cat.id" :value="cat.id">{{ cat.label }} ({{ cat.id }})</option>
                </select>
              </div>
              <div class="meta-field-group">
                <label class="meta-field-label">Racik Judul Menarik Otomatis</label>
                <select v-model="form.ai_title_mode" class="form-select" style="width: 100%; padding: 8px 10px;">
                  <option value="hybrid">✨ Hybrid (Gemini AI + Smart Lokal)</option>
                  <option value="local">⚡ Smart Rule Lokal Saja</option>
                  <option value="gemini">🤖 Gemini AI Utama</option>
                  <option value="off">📝 Nama File Asli</option>
                </select>
              </div>
            </div>

            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px;">
              <div class="meta-field-group">
                <label class="meta-field-label">Format Judul (<code>{filename}</code> / <code>{smart_title}</code>)</label>
                <input type="text" v-model="form.title_format" class="meta-text-input" style="width: 100%;" placeholder="{filename}" />
              </div>
              <div class="meta-field-group">
                <label class="meta-field-label">Refresh Token Channel Khusus (Opsional)</label>
                <input type="text" v-model="form.refresh_token" placeholder="Kosongkan untuk pakai OAuth Global" class="meta-text-input font-mono" style="width: 100%;" />
              </div>
            </div>

            <div class="meta-field-group">
              <label class="meta-field-label">Deskripsi Template</label>
              <textarea
                v-model="form.description"
                rows="5"
                class="meta-textarea"
                style="width: 100%; min-height: 125px; padding: 10px 12px; font-size: 13px; line-height: 1.5; resize: vertical;"
                placeholder="Kosongkan agar otomatis diracik sesuai tema, atau isi template deskripsi dengan {filename} dan {date}..."
              ></textarea>
            </div>

            <div class="meta-field-group">
              <div class="field-label-line" style="display: flex; justify-content: space-between; align-items: center; gap: 8px;">
                <label class="meta-field-label" style="margin: 0;">Tags Video (Pisahkan dengan koma)</label>
                <button type="button" class="btn-change-template-link" style="font-size: 12px;" @click="onNicheChange">
                  <i class="ti ti-tags"></i> Isi Tag Sesuai Tema/Kategori
                </button>
              </div>
              <textarea
                v-model="form.tags"
                rows="3"
                class="meta-textarea"
                style="width: 100%; min-height: 88px; padding: 10px 12px; font-size: 13px; line-height: 1.5; resize: vertical;"
                placeholder="tag1, tag2, tag3..."
              ></textarea>
            </div>
          </div>

          <div class="modal-footer" style="padding-top: 8px; border-top: 1px solid #e2e8f0;">
            <button type="button" class="btn btn-secondary" @click="$emit('close')">Batal</button>
            <button type="submit" class="btn btn-primary" :disabled="isSaving">
              <i class="ti ti-loader-2 spin-anim" v-if="isSaving"></i>
              <i class="ti ti-device-floppy" v-else></i>
              <span>{{ isSaving ? 'Menyimpan...' : (isEditing ? 'Simpan Perubahan Setup' : 'Simpan Profil Scheduler') }}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, computed, watch } from 'vue'

const props = defineProps({
  show: { type: Boolean, default: false },
  profile: { type: Object, default: null },
  categories: { type: Array, default: () => [] },
  niches: { type: Array, default: () => [] },
  defaultFolder: { type: String, default: '/media/youtube' },
  defaultTitleFormat: { type: String, default: '{filename}' },
  defaultDescription: { type: String, default: '' },
  defaultTags: { type: String, default: '' },
  defaultPrivacy: { type: String, default: 'public' },
  defaultCategory: { type: String, default: '28' },
  defaultNiche: { type: String, default: 'diskusi_kritis' },
  defaultAiMode: { type: String, default: 'hybrid' },
  defaultThumbMode: { type: String, default: 'auto_frame' }
})

const emit = defineEmits(['close', 'saved'])
const { apiFetch } = useApi()
const { showSuccess, showError, showConfirm } = useAlertPopup()

const daysList = [
  { key: 'Sun', letter: 'S', label: 'Min' },
  { key: 'Mon', letter: 'M', label: 'Sen' },
  { key: 'Tue', letter: 'T', label: 'Sel' },
  { key: 'Wed', letter: 'W', label: 'Rab' },
  { key: 'Thu', letter: 'T', label: 'Kam' },
  { key: 'Fri', letter: 'F', label: 'Jum' },
  { key: 'Sat', letter: 'S', label: 'Sab' }
]

const isSaving = ref(false)
const newTimeInput = ref('19:00')
const customDailyNum = ref(2)
const intervalVal = ref(30)
const intervalUnit = ref('minutes')

const browser = reactive({
  show: false,
  loading: false,
  current_path: '',
  parent_path: null,
  video_count: 0,
  roots: [],
  folders: []
})

const form = reactive({
  id: null,
  title: '',
  folder: '/media/youtube',
  enabled: true,
  mode: 'specific_days',
  active_days: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
  upload_times: ['09:00', '17:00'],
  daily_limit: '2',
  timezone_offset: '7',
  auto_delete_days: 7,
  title_format: '{filename}',
  description: '',
  tags: '',
  privacy: 'public',
  category: '28',
  niche: 'diskusi_kritis',
  ai_title_mode: 'hybrid',
  thumbnail_mode: 'auto_frame',
  refresh_token: ''
})

const isEditing = computed(() => Boolean(form.id))

const hydrateForm = () => {
  browser.show = false
  const p = props.profile
  if (p) {
    const payload = p.action_payload || p
    form.id = p.id
    form.title = p.title || ''
    form.folder = payload.folder || '/media/youtube'
    form.enabled = Boolean(p.enabled)
    form.mode = payload.mode || 'specific_days'
    form.active_days = Array.isArray(payload.active_days) && payload.active_days.length ? [...payload.active_days] : ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
    form.upload_times = Array.isArray(payload.upload_times) ? [...payload.upload_times] : ['09:00', '17:00']
    form.daily_limit = String(payload.daily_limit || '2')
    customDailyNum.value = form.daily_limit === 'unlimited' ? 2 : Math.max(1, Math.min(10, Number(form.daily_limit) || 2))
    form.timezone_offset = String(payload.timezone_offset || '7')
    form.auto_delete_days = payload.auto_delete_days ?? 7
    form.title_format = payload.title_format || props.defaultTitleFormat || '{filename}'
    form.description = payload.description || ''
    form.tags = payload.tags || ''
    form.privacy = payload.privacy || 'public'
    form.category = String(payload.category || '28')
    form.niche = payload.niche || props.defaultNiche || 'diskusi_kritis'
    form.ai_title_mode = payload.ai_title_mode || 'hybrid'
    form.thumbnail_mode = payload.thumbnail_mode || 'auto_frame'
    form.refresh_token = payload.has_custom_token || payload.refresh_token === '__KEEP__' ? '__KEEP__' : ''
    const iv = Number(payload.interval_minutes || 30)
    if (iv >= 60 && iv % 60 === 0) {
      intervalUnit.value = 'hours'
      intervalVal.value = iv / 60
    } else {
      intervalUnit.value = 'minutes'
      intervalVal.value = iv
    }
  } else {
    form.id = null
    form.title = ''
    form.folder = props.defaultFolder || '/media/youtube'
    form.enabled = true
    form.mode = 'specific_days'
    form.active_days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
    form.upload_times = ['09:00', '17:00']
    form.daily_limit = '2'
    customDailyNum.value = 2
    form.timezone_offset = '7'
    form.auto_delete_days = 7
    form.title_format = props.defaultTitleFormat || '{filename}'
    form.description = props.defaultDescription || ''
    form.category = props.defaultCategory || '28'
    form.niche = props.defaultNiche || 'diskusi_kritis'
    form.ai_title_mode = props.defaultAiMode || 'hybrid'
    form.tags = props.defaultTags || ''
    form.privacy = props.defaultPrivacy || 'public'
    form.thumbnail_mode = props.defaultThumbMode || 'auto_frame'
    form.refresh_token = ''
    intervalUnit.value = 'minutes'
    intervalVal.value = 30
  }
}

watch(() => [props.show, props.profile], ([visible]) => {
  if (visible) hydrateForm()
}, { immediate: true })

const toggleDay = (key) => {
  if (form.active_days.includes(key)) {
    form.active_days = form.active_days.filter(d => d !== key)
  } else {
    form.active_days.push(key)
  }
}

const addTimeSlot = () => {
  const val = (newTimeInput.value || '').trim()
  if (!val || form.upload_times.length >= 10) return
  if (!form.upload_times.includes(val)) {
    form.upload_times = [...form.upload_times, val].sort()
  }
}

const setIntervalPreset = (val, unit) => {
  intervalVal.value = val
  intervalUnit.value = unit
}

const applyDailyInput = () => {
  const clamped = Math.max(1, Math.min(10, Math.round(Number(customDailyNum.value) || 1)))
  customDailyNum.value = clamped
  form.daily_limit = String(clamped)
}

const selectDailyPreset = (val) => {
  form.daily_limit = val
  if (val !== 'unlimited') customDailyNum.value = Number(val)
}

const onNicheChange = () => {
  const found = props.niches.find(n => n.key === form.niche)
  if (!found) return
  form.category = found.youtube_category_id || form.category
  if (found.tags) form.tags = found.tags
}

const openInlineFolderBrowser = async (targetPath = '') => {
  browser.show = true
  browser.loading = true
  try {
    const q = targetPath ? `?path=${encodeURIComponent(targetPath)}` : ''
    const res = await apiFetch(`/youtube/browse${q}`)
    browser.current_path = res.current_path || ''
    browser.parent_path = res.parent_path || null
    browser.video_count = res.video_count || 0
    browser.roots = res.roots || []
    browser.folders = res.folders || []
  } catch (err) {
    showError('Gagal membuka folder server: ' + (err?.data?.detail || err.message), 'Gagal Browse')
  } finally {
    browser.loading = false
  }
}

const applyBrowsedFolder = () => {
  if (browser.current_path) form.folder = browser.current_path
  browser.show = false
}

const saveWithConfirm = async () => {
  const ivMins = intervalUnit.value === 'hours'
    ? Math.max(1, Math.min(24, Number(intervalVal.value) || 1)) * 60
    : Math.max(1, Math.min(1440, Number(intervalVal.value) || 30))

  const confirmed = await showConfirm(
    `Yakin ingin ${isEditing.value ? 'memperbarui' : 'menyimpan'} setup "${form.title}"?\n• Folder: ${form.folder}\n• Visibilitas: ${form.privacy.toUpperCase()} | Kuota: ${form.daily_limit === 'unlimited' ? 'Tanpa Batas' : form.daily_limit + 'x/hari'}\n• Auto-Hapus File: ${form.auto_delete_days > 0 ? form.auto_delete_days + ' hari (Log DB permanen)' : 'Nonaktif'}`,
    { title: 'Konfirmasi Simpan Setup Scheduler', type: 'warning', confirmText: 'Ya, Simpan Setup' }
  )
  if (!confirmed) return

  isSaving.value = true
  try {
    const body = {
      title: form.title.trim(),
      folder: form.folder.trim(),
      enabled: form.enabled,
      mode: form.mode,
      active_days: form.active_days,
      upload_times: form.upload_times.slice(0, 10),
      interval_minutes: ivMins,
      daily_limit: form.daily_limit,
      timezone_offset: form.timezone_offset,
      auto_delete_days: Math.max(0, Math.min(365, Number(form.auto_delete_days) || 0)),
      title_format: form.title_format,
      description: form.description,
      tags: form.tags,
      privacy: form.privacy,
      category: form.category,
      niche: form.niche,
      ai_title_mode: form.ai_title_mode,
      thumbnail_mode: form.thumbnail_mode,
      refresh_token: (form.refresh_token || '').trim() || '__CLEAR__'
    }
    if (isEditing.value) {
      await apiFetch(`/youtube/schedulers/${form.id}`, { method: 'PUT', body })
    } else {
      await apiFetch('/youtube/schedulers', { method: 'POST', body })
    }
    emit('saved')
    emit('close')
    showSuccess(`Setup "${form.title}" berhasil disimpan & tersinkron 2 arah antara YouTube Studio dan Smart Scheduler! 🚀`, 'Setup Tersimpan')
  } catch (err) {
    showError('Gagal menyimpan setup scheduler: ' + (err?.data?.detail || err.message), 'Gagal Simpan')
  } finally {
    isSaving.value = false
  }
}
</script>
