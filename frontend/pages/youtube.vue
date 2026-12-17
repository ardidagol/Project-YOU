<template>
  <div class="youtube-studio-page">
    <!-- TOP BREADCRUMB BAR -->
    <div class="page-top-bar">
      <h1 class="page-main-title">YouTube Video Studio &amp; Publisher</h1>
      <div class="breadcrumb-pill">
        <i class="ti ti-home home-icon"></i>
        <NuxtLink to="/" class="bc-link">Home</NuxtLink>
        <span class="bc-sep">/</span>
        <span class="bc-current">Upload YouTube</span>
      </div>
    </div>

    <!-- HERO HEADER CARD -->
    <div class="yt-hero-card">
      <div class="hero-top-row">
        <div class="hero-left-content">
          <div class="yt-brand-logo">
            <i class="ti ti-brand-youtube"></i>
          </div>
          <div class="hero-text-block">
            <div class="hero-title-line">
              <h2 class="hero-title">YouTube Video Studio</h2>
              <span class="badge-v3">v3 API</span>
              <span class="badge-oauth" :class="isOAuthConnected ? 'oauth-connected' : 'oauth-warning'">
                {{ isOAuthConnected ? 'OAuth Terhubung' : 'OAuth Belum Lengkap' }}
              </span>
            </div>
            <p class="hero-desc">
              Upload video dan klip rekaman ke YouTube. Dilengkapi auto-title dari nama file, kustomisasi template, auto-refresh token, dan scheduler otomatis harian.
            </p>
          </div>
        </div>

        <!-- Right Action Buttons in Banner -->
        <div class="hero-action-buttons">
          <button type="button" class="btn-hero-guide" @click="activeTab = 'guide'">
            <i class="ti ti-help"></i>
            <span>Panduan Setup Token</span>
          </button>
          <button type="button" class="btn-hero-settings" @click="activeTab = 'settings'">
            <i class="ti ti-adjustments"></i>
            <span>Setup Template &amp; Token</span>
          </button>
        </div>
      </div>

      <!-- Horizontal Tabs inside the Hero Card -->
      <div class="hero-tabs-divider"></div>
      <div class="hero-tabs-list">
        <button 
          type="button"
          class="hero-tab-item" 
          :class="{ 'active': activeTab === 'upload' }" 
          @click="activeTab = 'upload'"
        >
          <i class="ti ti-upload"></i>
          <span>Upload Studio</span>
        </button>

        <button 
          type="button"
          class="hero-tab-item" 
          :class="{ 'active': activeTab === 'scheduler' }" 
          @click="activeTab = 'scheduler'"
        >
          <i class="ti ti-clock"></i>
          <span>Scheduler Folder &amp; Kuota Harian</span>
        </button>

        <button 
          type="button"
          class="hero-tab-item" 
          :class="{ 'active': activeTab === 'history' }" 
          @click="activeTab = 'history'"
        >
          <i class="ti ti-layout-grid"></i>
          <span>Koleksi Video ({{ videos.length }})</span>
        </button>

        <button 
          type="button"
          class="hero-tab-item" 
          :class="{ 'active': activeTab === 'settings' }" 
          @click="activeTab = 'settings'"
        >
          <i class="ti ti-settings"></i>
          <span>Pengaturan Template &amp; OAuth</span>
        </button>

        <button 
          type="button"
          class="hero-tab-item" 
          :class="{ 'active': activeTab === 'guide' }" 
          @click="activeTab = 'guide'"
        >
          <i class="ti ti-help-circle"></i>
          <span>Panduan &amp; Setup Token</span>
        </button>
      </div>
    </div>

    <!-- ========================================================================= -->
    <!-- TAB 1: UPLOAD STUDIO (2-COLUMN GRID) -->
    <!-- ========================================================================= -->
    <div v-if="activeTab === 'upload'" class="yt-two-col-layout">
      <!-- KOLOM KIRI: File Video & Detail Metadata -->
      <div class="yt-main-col">
        <!-- Card 1: File Video Dropzone -->
        <div class="white-card file-picker-card">
          <div class="card-section-label">
            <i class="ti ti-file-text"></i>
            <span>FILE VIDEO (JUDUL OTOMATIS DIAMBIL DARI NAMA FILE)</span>
          </div>

          <!-- Dropzone -->
          <div 
            v-if="!selectedFile"
            class="yt-dashed-dropzone"
            :class="{ 'is-dragging': isDragging }"
            @dragover.prevent="isDragging = true"
            @dragleave.prevent="isDragging = false"
            @drop.prevent="handleDrop"
            @click="fileInputRef?.click()"
          >
            <input 
              ref="fileInputRef" 
              type="file" 
              accept="video/*" 
              class="hidden-file-input" 
              @change="handleFileChange"
            />
            <div class="drop-circle-icon">
              <i class="ti ti-cloud-upload"></i>
            </div>
            <div class="drop-main-text">
              Pilih file video (.mp4, .mov, .webm, .mkv)
            </div>
            <div class="drop-sub-text">
              Judul dan deskripsi otomatis terisi dari nama file &amp; template yang Anda tentukan.
            </div>
          </div>

          <!-- Video Terpilih & Preview -->
          <div v-else class="selected-file-preview-wrap">
            <div class="video-player-preview">
              <video :src="previewUrl" controls class="preview-video-tag"></video>
            </div>
            <div class="file-badge-row">
              <div class="file-badge-left">
                <div class="badge-icon-red">
                  <i class="ti ti-movie"></i>
                </div>
                <div>
                  <div class="file-title-text">{{ selectedFile.name }}</div>
                  <div class="file-size-text">{{ formatBytes(selectedFile.size) }} &bull; {{ selectedFile.type || 'Video' }}</div>
                </div>
              </div>
              <button type="button" class="btn-change-file" @click="clearFile">
                <i class="ti ti-trash"></i> Ganti File
              </button>
            </div>
          </div>
        </div>

        <!-- Card 2: DETAIL & METADATA VIDEO -->
        <div class="white-card metadata-card">
          <div class="metadata-card-header">
            <div class="metadata-header-title">
              <i class="ti ti-sparkles text-amber"></i>
              <span>DETAIL &amp; METADATA VIDEO</span>
            </div>
            <span class="metadata-header-sub">Dapat diedit bebas sebelum upload</span>
          </div>

          <!-- Input Judul -->
          <div class="meta-field-group">
            <div class="field-label-line">
              <label class="meta-field-label">
                Judul Video (Otomatis dari Nama File) <span class="text-danger">*</span>
              </label>
              <span class="char-counter">{{ title.length }}/100 Karakter</span>
            </div>
            <input 
              type="text" 
              v-model="title" 
              maxlength="100" 
              class="meta-text-input" 
              placeholder="Contoh: [Teras Studio] Video 2026-10-26"
            />
          </div>

          <!-- Input Deskripsi -->
          <div class="meta-field-group">
            <div class="field-label-line">
              <label class="meta-field-label">Deskripsi Lengkap</label>
              <button 
                type="button" 
                class="btn-change-template-link" 
                @click="activeTab = 'settings'"
              >
                Ubah Template Default
              </button>
            </div>
            <textarea 
              v-model="description" 
              rows="6" 
              class="meta-textarea" 
              placeholder="Tuliskan deskripsi video di sini..."
            ></textarea>
          </div>

          <!-- Input Tags -->
          <div class="meta-field-group">
            <label class="meta-field-label mb-1">Tags (Pisahkan dengan tanda koma)</label>
            <input 
              type="text" 
              v-model="tags" 
              class="meta-text-input" 
              placeholder="teras-studio, video, home-vlog, tutorial, shorts, content"
            />
          </div>
        </div>
      </div>

      <!-- KOLOM KANAN: Visibilitas & Eksekusi Upload -->
      <div class="yt-side-col">
        <!-- Card 1: VISIBILITAS & KATEGORI -->
        <div class="white-card side-card">
          <div class="side-card-header">
            <i class="ti ti-lock text-danger"></i>
            <span>VISIBILITAS &amp; KATEGORI</span>
          </div>

          <div class="privacy-select-list">
            <!-- Unlisted (Rekomendasi) -->
            <div 
              class="privacy-choice-card" 
              :class="{ 'is-selected': privacy === 'unlisted' }"
              @click="privacy = 'unlisted'"
            >
              <input type="radio" name="privacy" value="unlisted" :checked="privacy === 'unlisted'" class="radio-dot" />
              <div class="privacy-info-wrap">
                <div class="choice-title-line">
                  <span class="choice-title-bold">Unlisted (Tidak Publik)</span>
                  <span class="rec-badge">Rekomendasi</span>
                </div>
                <p class="choice-subtext">Hanya yang memiliki link yang dapat menonton video.</p>
              </div>
            </div>

            <!-- Private -->
            <div 
              class="privacy-choice-card" 
              :class="{ 'is-selected': privacy === 'private' }"
              @click="privacy = 'private'"
            >
              <input type="radio" name="privacy" value="private" :checked="privacy === 'private'" class="radio-dot" />
              <div class="privacy-info-wrap">
                <div class="choice-title-line">
                  <i class="ti ti-lock text-danger"></i>
                  <span class="choice-title-bold">Private (Pribadi)</span>
                </div>
                <p class="choice-subtext">Hanya akun Google pengupload yang dapat menonton.</p>
              </div>
            </div>

            <!-- Public -->
            <div 
              class="privacy-choice-card" 
              :class="{ 'is-selected': privacy === 'public' }"
              @click="privacy = 'public'"
            >
              <input type="radio" name="privacy" value="public" :checked="privacy === 'public'" class="radio-dot" />
              <div class="privacy-info-wrap">
                <div class="choice-title-line">
                  <i class="ti ti-world text-info"></i>
                  <span class="choice-title-bold">Public (Publik)</span>
                </div>
                <p class="choice-subtext">Dapat dicari dan ditonton oleh siapa saja di YouTube.</p>
              </div>
            </div>
          </div>

          <!-- Kategori Video Dropdown -->
          <div class="category-field-group">
            <label class="meta-field-label mb-1">Kategori Video</label>
            <select v-model="category" class="category-dropdown-select">
              <option value="28">Sains &amp; Teknologi (Science &amp; Technology)</option>
              <option value="27">Pendidikan &amp; Tutorial (Education)</option>
              <option value="22">Blog &amp; Media Studio (People &amp; Blogs)</option>
              <option value="26">Panduan &amp; Cara Kerja (Howto &amp; Style)</option>
              <option value="24">Hiburan (Entertainment)</option>
            </select>
          </div>
        </div>

        <!-- Card 2: EKSEKUSI UPLOAD -->
        <div class="white-card side-card">
          <div class="side-card-header">
            <i class="ti ti-rocket text-danger"></i>
            <span>EKSEKUSI UPLOAD</span>
          </div>

          <!-- Progress Bar saat Upload -->
          <div v-if="isUploading" class="upload-progress-box">
            <div class="progress-title-row">
              <span class="text-danger flex items-center gap-1.5 font-bold text-xs">
                <i class="ti ti-loader-2 spin-anim"></i> Mengupload ke YouTube...
              </span>
              <span class="font-extrabold text-sm">{{ uploadProgress }}%</span>
            </div>
            <div class="progress-track-bg">
              <div class="progress-fill-red" :style="{ width: uploadProgress + '%' }"></div>
            </div>
            <div class="progress-meta-row">
              <span>{{ (uploadProgress * (selectedFile?.size || 0) / 100 / (1024*1024)).toFixed(1) }} MB</span>
              <span>{{ uploadSpeed || '5.2 MB/s' }}</span>
            </div>
          </div>

          <!-- Upload Sukses Alert -->
          <div v-if="lastUploadedVideo" class="upload-success-pill">
            <div class="flex items-center gap-2 text-success font-bold text-xs">
              <i class="ti ti-circle-check"></i> Video Berhasil Terbit!
            </div>
            <div class="text-xs font-semibold truncate">{{ lastUploadedVideo.title }}</div>
            <div class="flex gap-2 pt-1">
              <a :href="lastUploadedVideo.video_url" target="_blank" class="btn-watch-yt">
                <i class="ti ti-external-link"></i> Tonton di YouTube
              </a>
              <button type="button" class="btn-copy-yt" @click="copyLink(lastUploadedVideo.video_url)">
                <i class="ti ti-copy"></i> Salin Link
              </button>
            </div>
          </div>

          <!-- Tombol Eksekusi -->
          <div class="action-buttons-box">
            <button 
              type="button"
              class="btn-execute-upload" 
              :disabled="isUploading"
              @click="executeUpload"
            >
              <i class="ti ti-cloud-upload"></i>
              <span>{{ isUploading ? 'Mengupload ke YouTube...' : 'Upload ke YouTube Sekarang' }}</span>
            </button>

            <button 
              type="button"
              class="btn-copy-and-open" 
              @click="openYouTubeStudio"
            >
              <i class="ti ti-external-link text-danger"></i>
              <span>Salin Info &amp; Buka YouTube Studio</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- ========================================================================= -->
    <!-- TAB 2: SCHEDULER FOLDER & KUOTA HARIAN (MATCHING SCREENSHOT 2) -->
    <!-- ========================================================================= -->
    <div v-if="activeTab === 'scheduler'" class="yt-tab-pane">
      <!-- Card 1: Pemantauan Folder Lokal (Scheduler Auto-Upload) -->
      <div class="white-card">
        <div class="card-header-between">
          <div class="card-header-info">
            <div class="card-title-row">
              <i class="ti ti-folder text-danger text-lg"></i>
              <span class="card-title-text">Pemantauan Folder Lokal (Scheduler Auto-Upload)</span>
            </div>
            <p class="card-sub-text">
              Mendeteksi rekaman video di komputer Anda, memeriksa kuota harian, dan mengupload otomatis sesuai jadwal.
            </p>
          </div>
          <!-- Auto-Scheduler Background Toggle Switch -->
          <div class="card-header-action">
            <span class="action-label-text">Auto-Scheduler Background:</span>
            <label class="yt-switch">
              <input type="checkbox" v-model="autoSchedulerActive" @change="toggleAutoScheduler" />
              <span class="yt-slider"></span>
            </label>
          </div>
        </div>

        <!-- LIVE SCHEDULER STATUS PANEL -->
        <div
          style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; padding: 12px 14px; border-radius: 10px; border: 1px solid var(--border-color); background: rgba(59, 157, 130, 0.06); margin-bottom: 16px;"
        >
          <div style="flex: 1; min-width: 240px;">
            <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
              <span
                class="status-tag"
                :class="schedulerStatus.enabled ? (schedulerStatus.status === 'error' ? 'tag-danger' : 'tag-success') : 'tag-secondary'"
              >
                {{ schedulerStatus.is_busy || schedulerStatus.status === 'uploading' ? '⏳ SEDANG UPLOAD' : (schedulerStatus.enabled ? '🟢 SCHEDULER AKTIF' : '⚪ SCHEDULER NONAKTIF') }}
              </span>
              <span style="font-size: 12px; font-weight: 600;">
                Kuota Hari Ini: {{ schedulerStatus.uploaded_today }} / {{ schedulerStatus.daily_limit === 'unlimited' ? '∞' : schedulerStatus.daily_limit }}
              </span>
              <span style="font-size: 12px; color: var(--text-gray);">
                &bull; {{ schedulerStatus.next_schedule_info }}
              </span>
            </div>
            <div style="font-size: 12px; color: var(--text-gray); margin-top: 5px;">
              <span v-if="schedulerStatus.message"><b>Status:</b> {{ schedulerStatus.message }}</span>
              <span v-if="schedulerStatus.last_run_at"> &bull; Cek terakhir: <b>{{ formatTime(schedulerStatus.last_run_at) }}</b></span>
              <span v-if="schedulerStatus.last_upload_at"> &bull; Upload terakhir: <b>{{ formatTime(schedulerStatus.last_upload_at) }}</b></span>
            </div>
          </div>

          <div style="display: flex; gap: 8px; align-items: center;">
            <button type="button" class="btn-hero-guide" style="padding: 6px 10px; font-size: 12px;" @click="fetchSchedulerStatus">
              <i class="ti ti-refresh"></i> Refresh Status
            </button>
            <button
              type="button"
              class="btn-scan-action"
              style="padding: 6px 12px; font-size: 12px;"
              :disabled="isRunningSchedulerNow"
              @click="runSchedulerNow"
            >
              <i class="ti ti-loader-2 spin-anim" v-if="isRunningSchedulerNow"></i>
              <i class="ti ti-player-play" v-else></i>
              <span>{{ isRunningSchedulerNow ? 'Menjalankan...' : 'Jalankan Sekarang' }}</span>
            </button>
          </div>
        </div>

        <div class="meta-field-group">
          <label class="meta-field-label">Path Direktori Folder Rekaman (Linux / Docker / Windows)</label>
          <div class="input-action-row">
            <input 
              type="text" 
              v-model="settings.scheduler_folder" 
              placeholder="Contoh: /media/youtube atau /DATA/Media/Project Youtube" 
              class="meta-text-input" 
            />
            <button 
              type="button" 
              class="btn-scan-action" 
              :disabled="isScanningFolder"
              @click="scanFolder"
            >
              <i class="ti ti-loader-2 spin-anim" v-if="isScanningFolder"></i>
              <i class="ti ti-refresh" v-else></i>
              <span>{{ isScanningFolder ? 'Memindai...' : 'Scan Folder Sekarang' }}</span>
            </button>
            <button 
              type="button" 
              class="btn-hero-settings" 
              :disabled="isSavingScheduler"
              @click="saveSchedulerSettings"
            >
              <i class="ti ti-device-floppy"></i>
              <span>{{ isSavingScheduler ? 'Menyimpan...' : 'Simpan Path' }}</span>
            </button>
          </div>
          <div style="display: flex; gap: 10px; flex-wrap: wrap; margin-top: 10px; align-items: center;">
            <button 
              type="button" 
              class="btn-hero-guide" 
              style="padding: 6px 12px; font-size: 12px;"
              @click="openFolderBrowser()"
            >
              <i class="ti ti-folder-search"></i>
              <span>Pilih Folder Linux / Server</span>
            </button>
            <button 
              type="button" 
              class="btn-hero-guide" 
              style="padding: 6px 12px; font-size: 12px;"
              @click="localDirInputRef?.click()"
            >
              <i class="ti ti-device-laptop"></i>
              <span>Pilih Folder Luar (PC Lokal)</span>
            </button>
            <input 
              ref="localDirInputRef"
              type="file"
              webkitdirectory
              directory
              multiple
              style="display: none;"
              @change="handleLocalFolderPicked"
            />
          </div>
          <span class="field-hint">
            Di dalam Docker Linux, Anda dapat memilih folder lewat tombol <b>Pilih Folder Linux / Server</b> (misal <code>/media/youtube</code> atau <code>/host_fs/...</code>), atau pilih folder langsung dari komputer Anda lewat <b>Pilih Folder Luar (PC Lokal)</b>.
          </span>
        </div>

        <!-- Scanned Files List (Server / Linux) -->
        <div class="scanned-files-container" style="margin-top: 18px;">
          <div class="block-sub-heading">
            Daftar File Video Server / Linux ({{ scannedFiles.length }})
          </div>
          <div v-if="scannedFiles.length === 0" class="empty-state-text">
            Belum ada file video yang terdeteksi. Pilih folder Linux di atas lalu klik "Scan Folder Sekarang".
          </div>
          <div v-else class="scanned-items-list">
            <div v-for="f in scannedFiles" :key="f.filePath || f.fileName" class="scanned-file-row">
              <div class="file-badge-left">
                <i class="ti ti-video text-danger"></i>
                <div>
                  <span class="file-title-text">{{ f.fileName }}</span>
                  <span class="file-size-text" style="display: block;">{{ formatBytes(f.size) }} &bull; {{ f.filePath }}</span>
                </div>
              </div>
              <div style="display: flex; align-items: center; gap: 8px;">
                <span class="status-tag" :class="f.isUploaded ? 'tag-success' : 'tag-secondary'">
                  {{ f.isUploaded ? 'Sudah Diunggah' : 'Antrean' }}
                </span>
                <button
                  v-if="!f.isUploaded"
                  type="button"
                  class="btn-scan-action"
                  style="padding: 4px 10px; font-size: 11px;"
                  :disabled="uploadingItemPath === f.filePath"
                  @click="uploadServerFile(f)"
                >
                  <i class="ti ti-loader-2 spin-anim" v-if="uploadingItemPath === f.filePath"></i>
                  <i class="ti ti-upload" v-else></i>
                  <span>{{ uploadingItemPath === f.filePath ? 'Mengupload...' : 'Upload' }}</span>
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Local PC Folder Files List (Outside Server) -->
        <div v-if="localFolderFiles.length > 0" class="scanned-files-container" style="margin-top: 18px;">
          <div class="block-sub-heading">
            Daftar Video dari Folder PC Lokal: {{ localFolderName }} ({{ localFolderFiles.length }})
          </div>
          <div class="scanned-items-list">
            <div v-for="lf in localFolderFiles" :key="lf.key" class="scanned-file-row">
              <div class="file-badge-left">
                <i class="ti ti-device-laptop text-info"></i>
                <div>
                  <span class="file-title-text">{{ lf.name }}</span>
                  <span class="file-size-text" style="display: block;">{{ formatBytes(lf.size) }} &bull; {{ lf.relativePath }}</span>
                </div>
              </div>
              <div style="display: flex; align-items: center; gap: 8px;">
                <span class="status-tag" :class="lf.uploaded ? 'tag-success' : 'tag-secondary'">
                  {{ lf.uploaded ? 'Sudah Diunggah' : 'Siap Upload' }}
                </span>
                <button
                  v-if="!lf.uploaded"
                  type="button"
                  class="btn-scan-action"
                  style="padding: 4px 10px; font-size: 11px;"
                  :disabled="lf.uploading"
                  @click="uploadLocalBrowserFile(lf)"
                >
                  <i class="ti ti-loader-2 spin-anim" v-if="lf.uploading"></i>
                  <i class="ti ti-upload" v-else></i>
                  <span>{{ lf.uploading ? 'Mengupload...' : 'Upload' }}</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Card 2: Schedule (Pengaturan Jadwal Upload) -->
      <div class="white-card">
        <div class="card-header-between">
          <div class="card-header-info">
            <div class="card-title-row">
              <span class="schedule-badge-icon">
                <i class="ti ti-calendar"></i>
              </span>
              <span class="card-title-text">Schedule (Pengaturan Jadwal Upload)</span>
            </div>
            <p class="card-sub-text">
              Pilih mode bagaimana jadwal upload dijalankan. Opsi yang tidak terpakai otomatis disembunyikan agar form tetap ringkas &amp; fokus.
            </p>
          </div>
          <button 
            type="button" 
            class="btn-save-schedule-red"
            @click="saveJobSchedule"
          >
            <i class="ti ti-check"></i>
            <span>Simpan Pengaturan Jadwal</span>
          </button>
        </div>

        <!-- 2-COLUMN GRID (LEFT: RUN THE JOB, RIGHT: DYNAMIC MODE PANEL) -->
        <div class="schedule-two-col-grid">
          <!-- LEFT COLUMN: RUN THE JOB... -->
          <div class="run-job-container">
            <div class="run-job-header">
              <span>RUN THE JOB...</span>
              <span class="run-job-badge-pill">Pilih 1 Mode</span>
            </div>

            <div class="job-modes-list">
              <!-- Mode 1: ASAP -->
              <label 
                class="job-mode-card"
                :class="{ 'is-active': jobMode === 'asap' }"
                @click="jobMode = 'asap'"
              >
                <input type="radio" name="job_mode" value="asap" :checked="jobMode === 'asap'" class="job-mode-radio" />
                <div class="job-mode-body">
                  <div class="job-mode-title-row">
                    <span class="job-mode-name">As Soon as Possible</span>
                  </div>
                  <p class="job-mode-desc">Upload otomatis begitu ada rekaman video baru masuk ke folder.</p>
                </div>
              </label>

              <!-- Mode 2: Specific Days -->
              <label 
                class="job-mode-card"
                :class="{ 'is-active': jobMode === 'specific_days' }"
                @click="jobMode = 'specific_days'"
              >
                <input type="radio" name="job_mode" value="specific_days" :checked="jobMode === 'specific_days'" class="job-mode-radio" />
                <div class="job-mode-body">
                  <div class="job-mode-title-row">
                    <span class="job-mode-name">On Specific Days</span>
                    <span class="badge-subtle-red">Jadwal Rutin</span>
                  </div>
                  <p class="job-mode-desc">Jadwal teratur pada hari &amp; jam upload pilihan Anda.</p>
                </div>
              </label>

              <!-- Mode 3: Periodically -->
              <label 
                class="job-mode-card"
                :class="{ 'is-active': jobMode === 'periodically' }"
                @click="jobMode = 'periodically'"
              >
                <input type="radio" name="job_mode" value="periodically" :checked="jobMode === 'periodically'" class="job-mode-radio" />
                <div class="job-mode-body">
                  <div class="job-mode-title-row">
                    <span class="job-mode-name">Periodically</span>
                  </div>
                  <p class="job-mode-desc">Periksa folder secara berkala setiap interval waktu (misal: tiap 30 menit).</p>
                </div>
              </label>
            </div>
          </div>

          <!-- RIGHT COLUMN: DYNAMIC PANEL -->
          <div class="schedule-mode-dynamic-panel">
            <!-- PANEL 1: As Soon as Possible (Seketika) -->
            <div v-if="jobMode === 'asap'" class="mode-panel-box mode-asap-box">
              <div class="asap-title-row">
                <i class="ti ti-bolt text-emerald" style="font-size: 1.15rem;"></i>
                <span class="asap-title-text">Mode Aktif: As Soon as Possible (Seketika)</span>
              </div>
              <p class="asap-desc-text">
                Server akan terus memantau folder lokal Anda di latar belakang. Setiap kali terdeteksi file rekaman video baru (.mp4, .mov, .mkv) yang belum pernah diupload, sistem akan langsung mengunggahnya seketika.
              </p>
              <div class="asap-note-pill">
                <i class="ti ti-check text-emerald"></i>
                <span>Tidak memerlukan konfigurasi jam atau hari. Semua parameter waktu disembunyikan.</span>
              </div>
            </div>

            <!-- PANEL 2: On Specific Days -->
            <div v-if="jobMode === 'specific_days'" class="mode-panel-box mode-days-box">
              <!-- Days of Every Week (Hari Aktif): -->
              <div class="days-section">
                <div class="days-header-row">
                  <span class="section-label-bold">Days of Every Week (Hari Aktif):</span>
                  <div class="quick-days-actions">
                    <button type="button" class="btn-quick-day" @click="setWeekdays">Senin - Jumat</button>
                    <span class="quick-sep">&bull;</span>
                    <button type="button" class="btn-quick-day" @click="setAllDays">+ Setiap Hari</button>
                  </div>
                </div>

                <div class="days-buttons-grid">
                  <button 
                    type="button" 
                    v-for="d in daysList" 
                    :key="d.key"
                    class="day-toggle-btn"
                    :class="{ 'is-active': selectedDays.includes(d.key) }"
                    @click="toggleDay(d.key)"
                  >
                    <span class="day-letter">{{ d.letter }}</span>
                    <span class="day-name">{{ d.label }}</span>
                  </button>
                </div>
              </div>

              <!-- Pilihan Jam Upload Bebas -->
              <div class="frequency-section">
                <div class="days-header-row" style="margin-bottom: 8px;">
                  <span class="section-label-bold">Mau Upload di Jam Berapa Saja:</span>
                  <select v-model="timezoneOffset" class="form-select" style="width: auto; padding: 4px 10px; font-size: 12px;">
                    <option value="7">WIB (UTC+7)</option>
                    <option value="8">WITA (UTC+8)</option>
                    <option value="9">WIT (UTC+9)</option>
                    <option value="0">UTC (UTC+0)</option>
                  </select>
                </div>

                <!-- Input Tambah Jam Upload -->
                <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin-bottom: 10px;">
                  <input
                    type="time"
                    v-model="newUploadTime"
                    class="meta-text-input"
                    style="width: 140px; padding: 6px 10px;"
                  />
                  <button type="button" class="btn-scan-action" style="padding: 6px 12px; font-size: 12px;" @click="addUploadTime()">
                    <i class="ti ti-plus"></i> Tambah Jam
                  </button>
                </div>

                <!-- Preset Cepat Jam -->
                <div class="quick-intervals-row" style="margin-bottom: 10px;">
                  <span class="quick-pills-label">Tambah cepat:</span>
                  <div class="quick-pills-wrap">
                    <button
                      v-for="preset in quickHourPresets"
                      :key="preset"
                      type="button"
                      class="quick-minute-pill"
                      :class="{ 'is-active': uploadTimes.includes(preset) }"
                      @click="toggleUploadTime(preset)"
                    >
                      {{ preset }}
                    </button>
                  </div>
                </div>

                <!-- Daftar Jam Terpilih -->
                <div v-if="uploadTimes.length === 0" class="empty-state-text" style="padding: 8px 10px;">
                  Belum ada jam upload dipilih. Tambahkan minimal 1 jam di atas.
                </div>
                <div v-else style="display: flex; gap: 8px; flex-wrap: wrap;">
                  <span
                    v-for="t in uploadTimes"
                    :key="t"
                    class="status-tag tag-success"
                    style="display: inline-flex; align-items: center; gap: 6px; padding: 5px 10px; font-size: 12px;"
                  >
                    <i class="ti ti-clock"></i>
                    <b>{{ t }}</b>
                    <button
                      type="button"
                      @click="removeUploadTime(t)"
                      style="background: none; border: none; color: inherit; cursor: pointer; font-weight: 700; padding: 0; line-height: 1;"
                      title="Hapus jam ini"
                    >
                      &times;
                    </button>
                  </span>
                </div>
              </div>
            </div>

            <!-- PANEL 3: Periodically -->
            <div v-if="jobMode === 'periodically'" class="mode-panel-box mode-periodic-box">
              <div class="interval-section">
                <div class="section-label-bold">
                  Re-run every (Interval Periksa Folder):
                </div>
                <div class="interval-input-row">
                  <input 
                    type="number" 
                    v-model.number="intervalMinutes" 
                    min="5" 
                    max="1440" 
                    class="interval-number-input"
                  />
                  <span class="interval-label-unit">Menit Sekali</span>
                </div>
              </div>

              <div class="quick-intervals-section">
                <div class="quick-intervals-row">
                  <span class="quick-pills-label">Pilihan cepat:</span>
                  <div class="quick-pills-wrap">
                    <button 
                      type="button" 
                      class="quick-minute-pill"
                      :class="{ 'is-active': intervalMinutes === 15 }"
                      @click="intervalMinutes = 15"
                    >
                      15 Menit
                    </button>
                    <button 
                      type="button" 
                      class="quick-minute-pill"
                      :class="{ 'is-active': intervalMinutes === 30 }"
                      @click="intervalMinutes = 30"
                    >
                      30 Menit
                    </button>
                    <button 
                      type="button" 
                      class="quick-minute-pill"
                      :class="{ 'is-active': intervalMinutes === 60 }"
                      @click="intervalMinutes = 60"
                    >
                      1 Jam
                    </button>
                    <button 
                      type="button" 
                      class="quick-minute-pill"
                      :class="{ 'is-active': intervalMinutes === 120 }"
                      @click="intervalMinutes = 120"
                    >
                      2 Jam
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Daily Limit Section -->
        <div class="daily-limit-section" style="margin-top: 16px;">
          <div>
            <div class="card-title-text" style="font-size: 0.8125rem;">
              Batas Maksimal Upload Per Hari (Daily Limit):
            </div>
            <div class="card-sub-text" style="margin-top: 2px;">
              Membatasi jumlah video baru yang boleh diunggah server per harinya agar kuota teratur dan tidak boros bandwidth.
            </div>
          </div>
          <div class="limit-pills-row">
            <button 
              type="button" 
              class="limit-pill-btn" 
              :class="{ 'is-active': dailyLimit === '1' }"
              @click="dailyLimit = '1'"
            >
              1 Video / Hari
            </button>
            <button 
              type="button" 
              class="limit-pill-btn" 
              :class="{ 'is-active': dailyLimit === '2' }"
              @click="dailyLimit = '2'"
            >
              2 Video / Hari
            </button>
            <button 
              type="button" 
              class="limit-pill-btn" 
              :class="{ 'is-active': dailyLimit === 'unlimited' }"
              @click="dailyLimit = 'unlimited'"
            >
              Tanpa Batas
            </button>
          </div>
        </div>

        <!-- Collapsible: Integrasi Google Drive Folder -->
        <div class="collapsible-card" style="margin-top: 16px;">
          <div class="collapsible-header" @click="isDriveOpen = !isDriveOpen">
            <div style="display: flex; align-items: center; gap: 8px;">
              <i class="ti ti-brand-google-drive text-info" style="font-size: 1.15rem;"></i>
              <div>
                <span class="card-title-text" style="font-size: 0.8125rem; display: block;">
                  Integrasi Google Drive Folder (Opsi Tambahan / Lanjutan)
                </span>
                <span class="card-sub-text">
                  Klik jika ingin menyinkronkan video dari Google Drive
                </span>
              </div>
            </div>
            <i class="ti" :class="isDriveOpen ? 'ti-chevron-up' : 'ti-chevron-down'"></i>
          </div>
          <div v-if="isDriveOpen" class="collapsible-body">
            <p class="card-sub-text" style="margin-bottom: 12px;">
              Fitur sinkronisasi otomatis Google Drive Folder memungkinkan server memantau folder cloud dan mengunduh rekaman baru secara otomatis sebelum dipublikasikan ke YouTube.
            </p>
            <div class="meta-field-group">
              <label class="meta-field-label">Google Drive Folder ID</label>
              <input 
                type="text" 
                v-model="settings.gdrive_folder_id" 
                placeholder="Contoh: 1A2B3C4D5E6F7G8H9I0J" 
                class="meta-text-input font-mono" 
              />
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- ========================================================================= -->
    <!-- TAB 3: KOLEKSI VIDEO (HISTORY) -->
    <!-- ========================================================================= -->
    <div v-if="activeTab === 'history'" class="white-card tab-content-card">
      <div class="tab-card-header">
        <h2 class="tab-card-title">
          <i class="ti ti-list text-danger"></i> Riwayat Publikasi Video YouTube
        </h2>
        <button type="button" class="btn-hero-guide" @click="fetchVideos">
          <i class="ti ti-refresh"></i> Refresh
        </button>
      </div>

      <div v-if="videos.length === 0" class="empty-state-text" style="padding: 32px;">
        Belum ada video yang diupload ke YouTube melalui aplikasi ini.
      </div>
      <div v-else class="custom-table-responsive">
        <table class="yt-data-table">
          <thead>
            <tr>
              <th>Judul Video</th>
              <th>Status Privasi</th>
              <th>Waktu Unggah</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="v in videos" :key="v.id">
              <td>
                <div class="file-title-text">{{ v.title }}</div>
                <div class="file-size-text">{{ v.file_name }}</div>
              </td>
              <td>
                <span class="status-tag tag-secondary uppercase" style="font-size: 10px;">{{ v.privacy || v.privacy_status }}</span>
              </td>
              <td style="font-size: 12px;">{{ formatTime(v.created_at) }}</td>
              <td>
                <a :href="v.video_url || `https://youtu.be/${v.youtube_id}`" target="_blank" class="btn-table-action">
                  <i class="ti ti-external-link"></i> Buka
                </a>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- ========================================================================= -->
    <!-- TAB 4: PENGATURAN TEMPLATE & OAUTH (MATCHING SCREENSHOT 3) -->
    <!-- ========================================================================= -->
    <div v-if="activeTab === 'settings'" class="yt-tab-pane">
      <!-- Card 1: Kustomisasi Default Judul, Deskripsi & Tags -->
      <div class="white-card">
        <div class="card-header-between">
          <div class="card-header-info">
            <div class="card-title-row">
              <i class="ti ti-sparkles text-amber text-lg"></i>
              <span class="card-title-text">Kustomisasi Default Judul, Deskripsi &amp; Tags</span>
            </div>
            <p class="card-sub-text">
              Atur format template yang otomatis diterapkan setiap kali Anda memilih file video.
            </p>
          </div>
          <button 
            type="button" 
            class="btn-scan-action"
            :disabled="isSavingTemplate"
            @click="saveTemplateSettings"
          >
            <i class="ti ti-loader-2 spin-anim" v-if="isSavingTemplate"></i>
            <i class="ti ti-check" v-else></i>
            <span>Simpan Template Video</span>
          </button>
        </div>

        <div class="meta-field-group">
          <label class="meta-field-label">Format Judul Default</label>
          <input 
            type="text" 
            v-model="settings.default_title_format" 
            class="meta-text-input" 
            placeholder="[Daily Standup] {filename}"
          />
          <span class="field-hint">Placeholder tersedia: <code class="text-danger">{filename}</code> <code class="text-danger">{date}</code></span>
        </div>

        <div class="meta-field-group">
          <label class="meta-field-label">Template Deskripsi Default</label>
          <textarea 
            v-model="settings.default_description" 
            rows="7" 
            class="meta-textarea font-mono" 
            placeholder="■ AGENDA &amp; CATATAN STANDUP..."
          ></textarea>
          <span class="field-hint">Placeholder: <code class="text-danger">{filename}</code> <code class="text-danger">{date}</code></span>
        </div>

        <div class="meta-field-group">
          <label class="meta-field-label">Default Tags (Pisahkan dengan tanda koma)</label>
          <input 
            type="text" 
            v-model="settings.default_tags" 
            class="meta-text-input" 
            placeholder="project-you, video, vlog, tutorial, shorts, konten"
          />
        </div>

        <!-- 2 Columns: Default Visibilitas & Kategori -->
        <div class="two-field-grid" style="margin-top: 14px;">
          <div class="meta-field-group">
            <label class="meta-field-label font-semibold">Visibilitas Default Video</label>
            <select v-model="settings.default_privacy" class="form-select">
              <option value="unlisted">🔒 Unlisted (Hanya yang punya link - Rekomendasi)</option>
              <option value="public">🌐 Public (Publik - Terbuka untuk umum)</option>
              <option value="private">👁️ Private (Pribadi - Hanya Anda)</option>
            </select>
            <span class="field-hint">Visibilitas yang otomatis dipakai saat upload terjadwal (Scheduler).</span>
          </div>

          <div class="meta-field-group">
            <label class="meta-field-label font-semibold">Kategori Default Video</label>
            <select v-model="settings.default_category" class="form-select">
              <option value="28">Sains &amp; Teknologi (28)</option>
              <option value="22">Orang &amp; Blog (22)</option>
              <option value="24">Hiburan / Entertainment (24)</option>
              <option value="27">Pendidikan / Tutorial (27)</option>
            </select>
            <span class="field-hint">Kategori channel YouTube untuk konten video ini.</span>
          </div>
        </div>
      </div>

      <!-- Card 2: Solusi Token Expired (OAuth 2.0 Refresh Token) -->
      <div class="white-card">
        <div class="card-header-between">
          <div class="card-header-info">
            <div class="card-title-row">
              <i class="ti ti-key text-danger text-lg"></i>
              <span class="card-title-text">
                Solusi Token Expired (OAuth 2.0 Refresh Token)
              </span>
              <span class="badge-v3" style="background: #fef3c7; color: #b45309; border-color: #fde68a;">
                {{ isOAuthConnected ? 'OAuth Terhubung' : 'Perlu Refresh Token' }}
              </span>
            </div>
            <p class="card-sub-text">
              Token Google (ya29...) otomatis kedaluwarsa setiap 60 menit. Dengan menyimpan Client ID, Secret, dan Refresh Token di bawah, backend akan memperbarui token secara otomatis sebelum setiap upload!
            </p>
          </div>
          <button 
            type="button" 
            class="btn-scan-action"
            :disabled="isSavingOAuth"
            @click="saveOAuthSettings"
          >
            <i class="ti ti-loader-2 spin-anim" v-if="isSavingOAuth"></i>
            <i class="ti ti-device-floppy" v-else></i>
            <span>Simpan Kredensial OAuth</span>
          </button>
        </div>

        <!-- Amber Notice Callout -->
        <div class="token-alert-notice" style="margin-bottom: 16px;">
          <div class="token-alert-text">
            <i class="ti ti-help-circle text-amber" style="font-size: 1.5rem; flex-shrink: 0;"></i>
            <div>
              <span style="font-weight: 700; display: block;">Belum punya Client ID, Secret, atau Refresh Token?</span>
              <span style="font-size: 0.75rem;">Buka panduan visual lengkap langkah demi langkah untuk mendapatkan token Google tanpa ribet</span>
            </div>
          </div>
          <button type="button" class="btn-open-guide-link" @click="activeTab = 'guide'">
            Buka Panduan Setup Token &rarr;
          </button>
        </div>

        <!-- 2 Columns: Client ID & Secret -->
        <div class="two-field-grid">
          <div class="meta-field-group">
            <label class="meta-field-label">Google OAuth Client ID</label>
            <input 
              type="text" 
              v-model="settings.client_id" 
              class="meta-text-input font-mono" 
              placeholder="Contoh: 123456789-abc.apps.googleusercontent.com"
            />
          </div>
          <div class="meta-field-group">
            <label class="meta-field-label">Google OAuth Client Secret</label>
            <input 
              type="password" 
              v-model="settings.client_secret" 
              class="meta-text-input font-mono" 
              placeholder="GOCSPX-..."
            />
          </div>
        </div>

        <!-- Full Width: Refresh Token -->
        <div class="meta-field-group" style="margin-top: 14px;">
          <div class="card-header-between" style="margin-bottom: 6px;">
            <label class="meta-field-label" style="margin-bottom: 0;">Google OAuth Refresh Token (Kunci Permanen)</label>
            <a 
              href="https://developers.google.com/oauthplayground" 
              target="_blank" 
              class="btn-step-action-link"
              style="padding: 2px 8px; font-size: 11px;"
            >
              <span>Dapatkan di OAuth Playground</span>
              <i class="ti ti-external-link"></i>
            </a>
          </div>
          <input 
            type="password" 
            v-model="settings.refresh_token" 
            class="meta-text-input font-mono" 
            placeholder="1//04..."
          />
        </div>

        <!-- Auto-Refresh Token Toggle & Status -->
        <div class="status-footer-row" style="flex-wrap: wrap; gap: 12px;">
          <div class="status-footer-text" style="flex: 1; min-width: 240px;">
            <div>
              <strong>Status Koneksi OAuth:</strong>
              <span :class="oauthStatusClass" style="margin-left: 6px; font-weight: 700;">
                {{ oauthStatusText }}
              </span>
            </div>
            <div style="font-size: 12px; color: var(--text-gray); margin-top: 4px;">
              <span>Auto-Refresh Background (tiap 5 menit): </span>
              <strong :class="isAutoRefreshEnabled ? 'text-success' : 'text-danger'">
                {{ isAutoRefreshEnabled ? 'AKTIF' : 'NONAKTIF' }}
              </strong>
              <span v-if="tokenExpiryText"> &bull; Berlaku s/d: <b>{{ tokenExpiryText }}</b></span>
              <span v-if="settings.last_refresh_at"> &bull; Terakhir diperbarui: <b>{{ formatTime(settings.last_refresh_at) }}</b></span>
            </div>
            <div v-if="settings.last_refresh_error" class="text-danger" style="font-size: 12px; margin-top: 4px; font-weight: 600;">
              <i class="ti ti-alert-triangle"></i> {{ settings.last_refresh_error }}
            </div>
          </div>

          <div style="display: flex; align-items: center; gap: 14px; flex-wrap: wrap;">
            <label style="display: flex; align-items: center; gap: 8px; cursor: pointer; font-size: 12px; font-weight: 600;">
              <input type="checkbox" v-model="isAutoRefreshEnabled" @change="saveOAuthSettings" />
              <span>Auto-Refresh Token</span>
            </label>
            <button 
              type="button" 
              class="btn-hero-settings"
              :disabled="isTestingToken"
              @click="testOAuthToken"
            >
              <i class="ti ti-loader-2 spin-anim" v-if="isTestingToken"></i>
              <i class="ti ti-refresh" v-else></i>
              <span>{{ isTestingToken ? 'Memperbarui...' : 'Perbarui & Uji Token Sekarang' }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- ========================================================================= -->
    <!-- TAB 5: PANDUAN & SETUP TOKEN (MATCHING SCREENSHOT 4) -->
    <!-- ========================================================================= -->
    <div v-if="activeTab === 'guide'" class="yt-tab-pane">
      <!-- Card Top: Panduan Setup Token -->
      <div class="white-card">
        <div class="card-header-between">
          <div class="card-header-info">
            <div class="card-title-row">
              <i class="ti ti-book text-danger text-lg"></i>
              <span class="card-title-text">Panduan Setup Token: Client ID, Secret &amp; Refresh Token</span>
            </div>
            <p class="card-sub-text">
              Ikuti panduan 4 langkah di bawah ini untuk mendapatkan kredensial Google OAuth 2.0 resmi secara gratis. Setelah Refresh Token terpasang, upload video dan auto-scheduler akan bekerja otomatis tanpa token pernah kedaluwarsa!
            </p>
          </div>
          <button 
            type="button" 
            class="btn-scan-action"
            @click="activeTab = 'settings'"
          >
            <span>Buka Form Input Token &rarr;</span>
          </button>
        </div>

        <!-- 3 Mini Status Cards -->
        <div class="token-status-mini-grid">
          <div class="mini-status-card" :class="{ 'filled': settings.client_id }">
            <i class="ti ti-key"></i>
            <div>
              <span class="status-lbl">GOOGLE CLIENT ID</span>
              <span class="status-val">{{ settings.client_id ? '✓ Sudah Terisi' : '✗ Belum Diisi' }}</span>
            </div>
          </div>
          <div class="mini-status-card" :class="{ 'filled': settings.client_secret }">
            <i class="ti ti-lock"></i>
            <div>
              <span class="status-lbl">CLIENT SECRET</span>
              <span class="status-val">{{ settings.client_secret ? '✓ Sudah Terisi' : '✗ Belum Diisi' }}</span>
            </div>
          </div>
          <div class="mini-status-card" :class="{ 'filled': settings.refresh_token }">
            <i class="ti ti-shield-check"></i>
            <div>
              <span class="status-lbl">REFRESH TOKEN (KUNCI UTAMA)</span>
              <span class="status-val">{{ settings.refresh_token ? '✓ Sudah Terisi' : '✗ Belum Diisi' }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Guide Steps 1-4 Container -->
      <div class="guide-steps-container">
        <!-- Step 1 Card -->
        <div class="guide-step-card">
          <div class="guide-step-header">
            <div class="guide-step-badge-row">
              <div class="step-number-circle">1</div>
              <div class="step-header-text">
                <h3 class="step-card-title">Buat Project &amp; Aktifkan YouTube Data API v3 di Google Cloud</h3>
                <p class="step-card-sub">Google Cloud Console adalah tempat membuat izin akses API YouTube untuk channel Anda.</p>
              </div>
            </div>
            <a href="https://console.cloud.google.com" target="_blank" class="btn-step-action-link">
              <span>Buka Google Cloud Console</span>
              <i class="ti ti-external-link"></i>
            </a>
          </div>
          <div class="guide-instruction-list">
            <div><b>1.1</b> Kunjungi <a href="https://console.cloud.google.com" target="_blank" class="text-danger" style="text-decoration: underline;">console.cloud.google.com</a> dan login menggunakan akun Google Anda.</div>
            <div><b>1.2</b> Klik dropdown project di kiri atas, lalu klik <b>"New Project"</b>. Beri nama (misal: <i>Teras Studio Uploader</i>) dan klik <b>Create</b>.</div>
            <div><b>1.3</b> Buka menu navigasi kiri: <b>APIs &amp; Services &gt; Library</b>. Ketik di pencarian <b>"YouTube Data API v3"</b>, klik lalu tekan tombol biru <b>"ENABLE"</b>.</div>
            <div class="card-sub-text"><i>(Opsional)</i> Jika Anda ingin auto-scan video dari folder Google Drive, aktifkan juga <b>"Google Drive API"</b> di Library yang sama.</div>
          </div>
        </div>

        <!-- Step 2 Card -->
        <div class="guide-step-card">
          <div class="guide-step-header">
            <div class="guide-step-badge-row">
              <div class="step-number-circle">2</div>
              <div class="step-header-text">
                <h3 class="step-card-title">Setup OAuth Consent Screen &amp; Buat Client ID (Credentials)</h3>
                <p class="step-card-sub">Langkah ini mendaftarkan izin aplikasi dan membuat pasangan Client ID &amp; Secret untuk identifikasi.</p>
              </div>
            </div>
            <a href="https://console.cloud.google.com/apis/credentials" target="_blank" class="btn-step-action-link">
              <span>Buka Halaman Credentials</span>
              <i class="ti ti-external-link"></i>
            </a>
          </div>

          <div class="guide-callout-box">
            <b>PENTING (Agar Refresh Token Tidak Hangus Tiap 7 Hari!):</b> Masuk ke <i>APIs &amp; Services &gt; OAuth consent screen</i>, pilih User Type: <b>External</b>. Setelah selesai setup, klik tombol <b>"PUBLISH APP"</b> (ubah status dari <i>Testing</i> menjadi <b>In Production</b>). Jika status masih <i>Testing</i>, Google otomatis mematikan Refresh Token setiap 7 hari! (Untuk pemakaian pribadi tidak perlu verifikasi Google, cukup klik <i>Advanced &gt; Go to ... (unsafe)</i> saat login).
          </div>

          <div class="guide-instruction-list">
            <div><b>2.1</b> Buka menu: <b>APIs &amp; Services &gt; Credentials</b>. Klik tombol <b>+ CREATE CREDENTIALS</b> di atas, lalu pilih <b>OAuth client ID</b>.</div>
            <div><b>2.2</b> Pilih Application type: <b>Web application</b>. Beri nama bebas (misal: <i>Teras Studio Web Client</i>).</div>
            <div>
              <b>2.3</b> Di bagian <b>Authorized redirect URIs</b>, klik <b>+ ADD URI</b> dan masukkan alamat ini persis:
              <div class="code-copy-box">
                <span>https://developers.google.com/oauthplayground</span>
                <button type="button" class="btn-inline-copy" @click="copyText('https://developers.google.com/oauthplayground', 'Redirect URI')">
                  <i class="ti ti-copy"></i> Salin URI
                </button>
              </div>
            </div>
            <div><b>2.4</b> Klik tombol <b>CREATE</b>. Google akan memunculkan jendela berisi Client ID dan Client Secret Anda. Salin keduanya atau biarkan tab tersebut terbuka!</div>
          </div>
        </div>

        <!-- Step 3 Card -->
        <div class="guide-step-card">
          <div class="guide-step-header">
            <div class="guide-step-badge-row">
              <div class="step-number-circle">3</div>
              <div class="step-header-text">
                <h3 class="step-card-title">Dapatkan Refresh Token Permanen via Google OAuth 2.0 Playground</h3>
                <p class="step-card-sub">OAuth Playground adalah alat resmi Google untuk menukar izin login menjadi Refresh Token permanen tanpa menulis kode.</p>
              </div>
            </div>
            <a href="https://developers.google.com/oauthplayground" target="_blank" class="btn-step-action-link">
              <span>Buka OAuth Playground</span>
              <i class="ti ti-external-link"></i>
            </a>
          </div>

          <div class="guide-instruction-list">
            <div><b>3.1</b> Buka <a href="https://developers.google.com/oauthplayground" target="_blank" class="text-danger" style="text-decoration: underline;">developers.google.com/oauthplayground</a>.</div>
            <div>
              <b>3.2</b> Klik ikon <b>Gear / Pengaturan (⚙)</b> di pojok kanan atas layar:
              <ul style="margin: 4px 0 0 20px; font-size: 12px;">
                <li>Centang kotak: <b>"Use your own OAuth credentials"</b></li>
                <li>Masukkan <b>OAuth Client ID</b> dan <b>OAuth Client Secret</b> Anda dari Langkah 2.</li>
                <li>Klik tombol <b>Close</b> pada popup konfigurasi.</li>
              </ul>
            </div>
            <div>
              <b>3.3</b> Pada kolom kiri <i>Step 1 (Select &amp; authorize APIs)</i>, masukkan scope izin upload YouTube pada kolom input teks paling bawah:
              <div class="code-copy-box">
                <span>https://www.googleapis.com/auth/youtube.upload</span>
                <button type="button" class="btn-inline-copy" @click="copyText('https://www.googleapis.com/auth/youtube.upload', 'Scope URI')">
                  <i class="ti ti-copy"></i> Salin Scope
                </button>
              </div>
            </div>
            <div>
              <b>3.4</b> Klik tombol biru <b>"Authorize APIs"</b>. Login dengan akun Google/YouTube Anda.
              <ul style="margin: 4px 0 0 20px; font-size: 12px; line-height: 1.5;">
                <li><b>PENTING (Jika 1 Akun Memiliki Banyak Channel / Brand Account):</b> Google akan menampilkan layar <i>"Pilih channel untuk melanjutkan"</i>. <b>Klik nama channel YouTube spesifik</b> yang ingin Anda jadikan tujuan upload video. Token otomatis terikat ke channel tersebut!</li>
                <li>Jika muncul layar peringatan <i>"Google hasn't verified this app"</i>, klik <b>Advanced</b> &gt; klik link di bawahnya <b>"Go to [Nama App] (unsafe)"</b> &gt; lalu klik <b>Continue / Lanjutkan</b>.</li>
              </ul>
            </div>
            <div>
              <b>3.5</b> Anda akan otomatis berpindah ke <i>Step 2 (Exchange authorization code for tokens)</i>. Klik tombol biru <b>"Exchange authorization code for tokens"</b>. Perhatikan response di panel sebelah kanan: salin nilai baris <b>"refresh_token"</b> (biasanya berawalan <code class="text-danger">1//...</code>).
            </div>
          </div>
        </div>

        <!-- Step 4 Card -->
        <div class="guide-step-card">
          <div class="guide-step-header">
            <div class="guide-step-badge-row">
              <div class="step-number-circle green">4</div>
              <div class="step-header-text">
                <h3 class="step-card-title">Simpan Kredensial ke Teras Studio &amp; Uji Coba Koneksi</h3>
                <p class="step-card-sub">Langkah terakhir: masukkan data ke tab Pengaturan dan uji validasi token.</p>
              </div>
            </div>
            <button type="button" class="btn-step-action-link" @click="activeTab = 'settings'">
              <span>Buka Tab Pengaturan &rarr;</span>
            </button>
          </div>

          <div class="guide-instruction-list">
            <div><b>4.1</b> Klik tab <b>"Pengaturan Template &amp; OAuth"</b> di atas.</div>
            <div><b>4.2</b> Masukkan <b>Client ID</b>, <b>Client Secret</b>, dan <b>Refresh Token</b> ke kolom masing-masing.</div>
            <div><b>4.3</b> Klik tombol <b>"Simpan Kredensial OAuth"</b>.</div>
            <div><b>4.4</b> Klik tombol <b>"Uji Refresh Token Sekarang"</b>. Jika muncul indikator hijau berhasil, konfigurasi Anda telah selesai sempurna!</div>
          </div>

          <button type="button" class="btn-scan-action" style="margin-top: 10px; width: fit-content;" @click="activeTab = 'settings'">
            <i class="ti ti-settings"></i>
            <span>Buka Tab Pengaturan &amp; Masukkan Token Sekarang</span>
          </button>
        </div>

        <!-- Zero-Config Alternative Card -->
        <div class="zero-config-card">
          <div class="zero-config-header">
            <i class="ti ti-sparkles" style="font-size: 1.25rem;"></i>
            <span>Sedang Buru-buru? Gunakan Alternatif Cepat Tanpa API (Zero-Config)</span>
          </div>
          <p class="zero-config-sub">
            Jika Anda belum sempat menyiapkan Google Cloud Project, Anda tetap dapat menggunakan Teras Studio untuk membuat judul dan deskripsi otomatis:
          </p>
          <div class="zero-config-steps">
            <div><b>1.</b> Buka tab <b>Upload Studio</b> dan pilih file rekaman video Anda.</div>
            <div><b>2.</b> Judul dan deskripsi otomatis terisi rapi sesuai template judul.</div>
            <div><b>3.</b> Klik tombol <b>"Salin Info &amp; Buka YouTube Studio"</b>.</div>
            <div><b>4.</b> Aplikasi otomatis menyalin seluruh informasi ke clipboard dan membuka tab web YouTube Studio. Anda cukup drag &amp; drop file lalu tekan <b>Ctrl + V</b> untuk paste deskripsi!</div>
          </div>
          <button type="button" class="btn-zero-config" @click="activeTab = 'upload'">
            Coba di Upload Studio &rarr;
          </button>
        </div>
      </div>
    </div>

    <!-- MODAL BROWSER FOLDER SERVER / LINUX -->
    <div v-if="folderModal.show" class="modal-backdrop" @click.self="folderModal.show = false">
      <div class="modal-box" style="max-width: 640px; width: 95%;">
        <div class="modal-header">
          <h3 class="modal-title">
            <i class="ti ti-folders text-primary"></i> Pilih Folder di Server / Linux
          </h3>
          <button type="button" class="btn-close" @click="folderModal.show = false">&times;</button>
        </div>

        <div class="modal-form">
          <!-- Shortcut Roots -->
          <div v-if="folderModal.roots.length > 0" style="display: flex; gap: 6px; flex-wrap: wrap;">
            <button
              v-for="r in folderModal.roots"
              :key="r.path"
              type="button"
              class="limit-pill-btn"
              :class="{ 'is-active': folderModal.current_path === r.path }"
              @click="openFolderBrowser(r.path)"
            >
              {{ r.label }}
            </button>
          </div>

          <!-- Path Saat Ini & Tombol Naik -->
          <div style="display: flex; align-items: center; gap: 8px; padding: 8px 12px; border-radius: 8px; border: 1px solid var(--border-color); background: rgba(59, 157, 130, 0.06);">
            <button
              type="button"
              class="btn btn-secondary"
              style="padding: 4px 10px; font-size: 12px;"
              :disabled="!folderModal.parent_path || folderModal.loading"
              @click="openFolderBrowser(folderModal.parent_path)"
            >
              <i class="ti ti-arrow-up"></i> Naik
            </button>
            <code style="flex: 1; font-size: 12px; word-break: break-all;">{{ folderModal.current_path }}</code>
            <span class="badge bg-label-success">{{ folderModal.video_count }} video</span>
          </div>

          <!-- Daftar Subfolder -->
          <div style="max-height: 280px; overflow-y: auto; border: 1px solid var(--border-color); border-radius: 8px; padding: 6px;">
            <div v-if="folderModal.loading" style="padding: 20px; text-align: center; color: var(--text-gray);">
              <i class="ti ti-loader-2 spin-anim"></i> Memuat direktori...
            </div>
            <div v-else-if="folderModal.folders.length === 0" style="padding: 18px; text-align: center; color: var(--text-gray); font-size: 13px;">
              Tidak ada subfolder di dalam direktori ini.
            </div>
            <div v-else style="display: flex; flex-direction: column; gap: 4px;">
              <button
                v-for="sub in folderModal.folders"
                :key="sub.path"
                type="button"
                class="scanned-file-row"
                style="width: 100%; text-align: left; cursor: pointer; border: 1px solid transparent;"
                @click="openFolderBrowser(sub.path)"
              >
                <div class="file-badge-left">
                  <i class="ti ti-folder text-warning"></i>
                  <span class="file-title-text">{{ sub.name }}</span>
                </div>
                <i class="ti ti-chevron-right" style="color: var(--text-gray);"></i>
              </button>
            </div>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="folderModal.show = false">Batal</button>
            <button type="button" class="btn btn-primary" :disabled="!folderModal.current_path" @click="confirmSelectedServerFolder">
              <i class="ti ti-check"></i> Pilih Folder Ini
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'

const { showSuccess, showError, showWarning } = useAlertPopup()

const config = useRuntimeConfig()
const apiBase = config.public.apiBase || 'http://localhost:8000/api'

const activeTab = ref('upload')
const isDragging = ref(false)
const selectedFile = ref(null)
const previewUrl = ref(null)
const fileInputRef = ref(null)

const title = ref('[Teras Studio] Video ' + new Date().toISOString().slice(0, 10))
const description = ref(`🎬 TERAS STUDIO — KONTEN & MEDIA\nTanggal: ${new Date().toISOString().slice(0, 10)}\n\n📌 DESKRIPSI & HIGHLIGHTS:\n- Video rekaman dan konten studio teras\n- Diproduksi dengan Teras Studio Suite\n\n🔗 SISTEM: Teras Studio Media & Automation Hub`)
const tags = ref('teras-studio, video, home-vlog, tutorial, shorts, content')
const privacy = ref('unlisted')
const category = ref('28')

const isUploading = ref(false)
const uploadProgress = ref(0)
const uploadSpeed = ref('')
const lastUploadedVideo = ref(null)
const videos = ref([])
const scannedFiles = ref([])
const localDirInputRef = ref(null)
const localFolderName = ref('')
const localFolderFiles = ref([])
const uploadingItemPath = ref('')

const folderModal = reactive({
  show: false,
  loading: false,
  current_path: '',
  parent_path: null,
  video_count: 0,
  roots: [],
  folders: []
})

const isScanningFolder = ref(false)
const isSavingTemplate = ref(false)
const isSavingOAuth = ref(false)
const isSavingScheduler = ref(false)
const isTestingToken = ref(false)

const jobMode = ref('asap')
const dailyLimit = ref('unlimited')
const autoSchedulerActive = ref(false)
const isDriveOpen = ref(false)
const isRunningSchedulerNow = ref(false)
const timezoneOffset = ref('7')
const newUploadTime = ref('19:00')
const uploadTimes = ref(['09:00', '17:00'])
const quickHourPresets = ['08:00', '12:00', '15:00', '17:00', '19:00', '21:00']

const schedulerStatus = reactive({
  enabled: false,
  is_busy: false,
  status: 'idle',
  message: '',
  uploaded_today: 0,
  daily_limit: 'unlimited',
  last_run_at: '',
  last_upload_at: '',
  next_schedule_info: 'Scheduler nonaktif'
})

// Pengaturan Dinamis Scheduler (Hari, Frekuensi, & Interval)
const daysList = [
  { key: 'Sun', letter: 'S', label: 'Min' },
  { key: 'Mon', letter: 'M', label: 'Sen' },
  { key: 'Tue', letter: 'T', label: 'Sel' },
  { key: 'Wed', letter: 'W', label: 'Rab' },
  { key: 'Thu', letter: 'T', label: 'Kam' },
  { key: 'Fri', letter: 'F', label: 'Jum' },
  { key: 'Sat', letter: 'S', label: 'Sab' }
]
const selectedDays = ref(['Mon', 'Tue', 'Wed', 'Thu', 'Fri'])
const intervalMinutes = ref(30)

const toggleDay = (key) => {
  if (selectedDays.value.includes(key)) {
    selectedDays.value = selectedDays.value.filter(d => d !== key)
  } else {
    selectedDays.value.push(key)
  }
}

const setWeekdays = () => {
  selectedDays.value = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
}

const setAllDays = () => {
  selectedDays.value = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
}

const settings = ref({
  client_id: '',
  client_secret: '',
  refresh_token: '',
  token_expiry: '0',
  auto_refresh_enabled: '1',
  last_refresh_at: '',
  last_refresh_error: '',
  default_title_format: '{filename} - Project YOU',
  default_description: `🎬 PROJECT YOU - KONTEN & MEDIA\nTanggal: {date}\nFile: {filename}\n\n📌 VIDEO HIGHLIGHTS:\n- Diproduksi dengan Project YOU`,
  default_tags: 'project-you, video, vlog, tutorial, shorts, konten',
  default_privacy: 'unlisted',
  default_category: '28',
  scheduler_folder: '/media/youtube',
  gdrive_folder_id: ''
})

const isAutoRefreshEnabled = computed({
  get: () => settings.value.auto_refresh_enabled !== '0',
  set: (val) => {
    settings.value.auto_refresh_enabled = val ? '1' : '0'
  }
})

const isOAuthConnected = computed(() => {
  return !!(settings.value.client_id && settings.value.refresh_token && !settings.value.last_refresh_error)
})

const oauthStatusClass = computed(() => {
  if (settings.value.last_refresh_error) return 'text-danger'
  return isOAuthConnected.value ? 'text-success' : 'text-danger'
})

const oauthStatusText = computed(() => {
  if (settings.value.last_refresh_error) return 'Refresh Token Kedaluwarsa / Perlu Diperbarui'
  if (!settings.value.client_id || !settings.value.refresh_token) return 'Belum ada token aktif atau belum lengkap.'
  return 'Token Aktif & Auto-Refresh Siap'
})

const tokenExpiryText = computed(() => {
  const exp = Number(settings.value.token_expiry || 0)
  if (!exp) return ''
  try {
    return new Date(exp).toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return ''
  }
})

const handleDrop = (e) => {
  isDragging.value = false
  const file = e.dataTransfer.files?.[0]
  if (file) handleFileSelected(file)
}

const handleFileChange = (e) => {
  const file = e.target.files?.[0]
  if (file) handleFileSelected(file)
}

const handleFileSelected = (file) => {
  selectedFile.value = file
  previewUrl.value = URL.createObjectURL(file)
  const cleanName = file.name.replace(/\.[^/.]+$/, '').replace(/[_-]+/g, ' ').trim()
  title.value = `[Teras Studio] ${cleanName}`
}

const clearFile = () => {
  selectedFile.value = null
  previewUrl.value = null
}

const executeUpload = async () => {
  if (isUploading.value) return

  if (!selectedFile.value) {
    showWarning('Silakan pilih atau seret berkas video terlebih dahulu ke area dropzone sebelum mengklik upload.', 'Berkas Belum Dipilih')
    return
  }

  if (!title.value || !title.value.trim()) {
    showWarning('Judul video tidak boleh kosong. Silakan tentukan judul sebelum mempublikasikan.', 'Judul Video Kosong')
    return
  }

  isUploading.value = true
  uploadProgress.value = 10

  const formData = new FormData()
  formData.append('file', selectedFile.value)
  formData.append('title', title.value.trim())
  formData.append('description', description.value)
  formData.append('tags', tags.value)
  formData.append('privacy', privacy.value)
  formData.append('category', category.value)

  try {
    uploadProgress.value = 45
    const res = await $fetch(`${apiBase}/youtube/upload-file`, {
      method: 'POST',
      body: formData
    })
    uploadProgress.value = 100
    lastUploadedVideo.value = res
    await fetchVideos()
    showSuccess(`Video "${res.title || title.value}" berhasil diunggah ke YouTube Studio! Tautan video siap ditonton atau dibagikan. 🚀`, 'Upload Berhasil')
  } catch (err) {
    showError('Upload gagal: ' + (err?.data?.detail || err.message), 'Gagal Unggah')
  } finally {
    isUploading.value = false
  }
}

const openYouTubeStudio = () => {
  const content = `Judul: ${title.value || '-'}\n\nDeskripsi:\n${description.value || '-'}\n\nTags:\n${tags.value || '-'}`
  navigator.clipboard.writeText(content)
  showSuccess('Informasi judul, deskripsi, dan tag video berhasil disalin ke clipboard! Tab YouTube Studio akan segera dibuka di tab baru. 📋', 'Metadata Disalin')
  window.open('https://studio.youtube.com', '_blank')
}

const fetchVideos = async () => {
  try {
    const res = await $fetch(`${apiBase}/youtube/videos`)
    videos.value = res || []
  } catch (err) {
    console.error(err)
  }
}

const addUploadTime = () => {
  const val = (newUploadTime.value || '').trim()
  if (!val) return
  if (!uploadTimes.value.includes(val)) {
    uploadTimes.value = [...uploadTimes.value, val].sort()
  }
}

const toggleUploadTime = (t) => {
  if (uploadTimes.value.includes(t)) {
    uploadTimes.value = uploadTimes.value.filter(x => x !== t)
  } else {
    uploadTimes.value = [...uploadTimes.value, t].sort()
  }
}

const removeUploadTime = (t) => {
  uploadTimes.value = uploadTimes.value.filter(x => x !== t)
}

const fetchSchedulerStatus = async () => {
  try {
    const res = await $fetch(`${apiBase}/youtube/scheduler/status`)
    if (res) {
      Object.assign(schedulerStatus, res)
      autoSchedulerActive.value = Boolean(res.enabled)
    }
  } catch (err) {
    console.error(err)
  }
}

const toggleAutoScheduler = async () => {
  const enabledVal = autoSchedulerActive.value ? '1' : '0'
  try {
    await $fetch(`${apiBase}/youtube/settings`, {
      method: 'POST',
      body: { scheduler_enabled: enabledVal }
    })
    await fetchSchedulerStatus()
    showSuccess(
      autoSchedulerActive.value
        ? 'Auto-Scheduler Background DIAKTIFKAN! Server akan otomatis memantau dan mengupload sesuai jadwal.'
        : 'Auto-Scheduler Background DINONAKTIFKAN.',
      'Status Scheduler'
    )
  } catch (err) {
    autoSchedulerActive.value = !autoSchedulerActive.value
    showError('Gagal mengubah status scheduler: ' + (err?.data?.detail || err.message), 'Gagal Simpan')
  }
}

const runSchedulerNow = async () => {
  isRunningSchedulerNow.value = true
  try {
    const res = await $fetch(`${apiBase}/youtube/scheduler/run-now`, { method: 'POST' })
    await Promise.all([fetchSchedulerStatus(), fetchVideos()])
    if (settings.value.scheduler_folder) {
      await scanFolder()
    }
    if (res?.uploaded) {
      showSuccess(`Scheduler berhasil mengupload "${res.file || res.title}" ke YouTube! 🚀`, 'Upload Scheduler Sukses')
    } else {
      showWarning(res?.message || 'Tidak ada video baru yang perlu diupload saat ini.', 'Info Scheduler')
    }
  } catch (err) {
    await fetchSchedulerStatus()
    showError('Gagal menjalankan scheduler: ' + (err?.data?.detail || err.message), 'Scheduler Gagal')
  } finally {
    isRunningSchedulerNow.value = false
  }
}

const fetchSettings = async () => {
  try {
    const res = await $fetch(`${apiBase}/youtube/settings`)
    if (res) {
      Object.assign(settings.value, res)
      if (!settings.value.scheduler_folder) {
        settings.value.scheduler_folder = '/media/youtube'
      }
      autoSchedulerActive.value = res.scheduler_enabled === '1'
      jobMode.value = res.scheduler_mode === 'time' ? 'specific_days' : (res.scheduler_mode || 'asap')
      dailyLimit.value = res.scheduler_daily_limit || 'unlimited'
      intervalMinutes.value = Number(res.scheduler_interval_minutes || 30)
      timezoneOffset.value = res.scheduler_timezone_offset || '7'
      if (res.scheduler_upload_times) {
        uploadTimes.value = res.scheduler_upload_times
          .split(',')
          .map(s => s.trim())
          .filter(Boolean)
          .sort()
      }
      if (res.scheduler_active_days) {
        const dayNumMap = { '1': 'Mon', '2': 'Tue', '3': 'Wed', '4': 'Thu', '5': 'Fri', '6': 'Sat', '7': 'Sun', '0': 'Sun' }
        selectedDays.value = res.scheduler_active_days
          .split(',')
          .map(s => dayNumMap[s.trim()] || s.trim())
          .filter(Boolean)
      }
    }
  } catch (err) {
    console.error(err)
  }
}

const saveOAuthSettings = async () => {
  const hasClientId = Boolean(settings.value.client_id && settings.value.client_id.trim())
  const hasClientSecret = Boolean(settings.value.client_secret && settings.value.client_secret.trim())

  if (!hasClientId || !hasClientSecret) {
    showWarning('Silakan lengkapi Client ID dan Client Secret OAuth sebelum menyimpan.', 'Data Kredensial Kosong')
    return
  }

  isSavingOAuth.value = true
  try {
    await $fetch(`${apiBase}/youtube/settings`, {
      method: 'POST',
      body: {
        client_id: settings.value.client_id.trim(),
        client_secret: settings.value.client_secret.trim(),
        refresh_token: (settings.value.refresh_token || '').trim(),
        auto_refresh_enabled: settings.value.auto_refresh_enabled || '1'
      }
    })
    await fetchSettings()
    showSuccess('Kredensial OAuth & pengaturan Auto-Refresh berhasil disimpan ke database! 🔑', 'Kredensial Disimpan')
  } catch (err) {
    showError('Gagal menyimpan kredensial: ' + (err?.data?.detail || err.message), 'Gagal Simpan')
  } finally {
    isSavingOAuth.value = false
  }
}

const saveTemplateSettings = async () => {
  const hasTitle = Boolean(settings.value.default_title_format && settings.value.default_title_format.trim())
  const hasDesc = Boolean(settings.value.default_description && settings.value.default_description.trim())

  if (!hasTitle && !hasDesc) {
    showWarning('Silakan isi format judul atau deskripsi template sebelum menyimpan.', 'Data Template Kosong')
    return
  }

  isSavingTemplate.value = true
  try {
    await $fetch(`${apiBase}/youtube/settings`, {
      method: 'POST',
      body: {
        default_title_format: settings.value.default_title_format,
        default_description: settings.value.default_description,
        default_tags: settings.value.default_tags,
        default_privacy: settings.value.default_privacy || 'unlisted',
        default_category: settings.value.default_category || '28'
      }
    })
    showSuccess('Template judul, deskripsi & tags berhasil disimpan! 📋', 'Template Disimpan')
  } catch (err) {
    showError('Gagal menyimpan template: ' + (err?.data?.detail || err.message), 'Gagal Simpan')
  } finally {
    isSavingTemplate.value = false
  }
}

const saveJobSchedule = async () => {
  if (jobMode.value === 'specific_days' && uploadTimes.value.length === 0) {
    showWarning('Pilih minimal 1 jam upload pada mode On Specific Days.', 'Jam Upload Kosong')
    return
  }

  try {
    await $fetch(`${apiBase}/youtube/settings`, {
      method: 'POST',
      body: {
        scheduler_enabled: autoSchedulerActive.value ? '1' : '0',
        scheduler_mode: jobMode.value,
        scheduler_active_days: selectedDays.value.join(','),
        scheduler_upload_times: uploadTimes.value.join(','),
        scheduler_interval_minutes: String(intervalMinutes.value || 30),
        scheduler_daily_limit: String(dailyLimit.value || 'unlimited'),
        scheduler_timezone_offset: String(timezoneOffset.value || '7')
      }
    })
    await fetchSchedulerStatus()

    let detailMsg = ''
    if (jobMode.value === 'asap') {
      detailMsg = 'Mode: As Soon as Possible (Seketika)'
    } else if (jobMode.value === 'specific_days') {
      const dayNames = selectedDays.value.map(k => {
        const found = daysList.find(d => d.key === k)
        return found ? found.label : k
      }).join(', ')
      detailMsg = `Mode: Hari (${dayNames || '-'}) Jam (${uploadTimes.value.join(', ')})`
    } else {
      detailMsg = `Mode: Berkala setiap ${intervalMinutes.value} menit`
    }
    showSuccess(`Pengaturan jadwal tersimpan ke server! ${detailMsg}, Kuota: ${dailyLimit.value}/hari. 📅`, 'Jadwal Disimpan')
  } catch (err) {
    showError('Gagal menyimpan jadwal: ' + (err?.data?.detail || err.message), 'Gagal Simpan')
  }
}

const copyText = (text, label) => {
  navigator.clipboard.writeText(text)
  showSuccess(`${label || 'Teks'} berhasil disalin ke clipboard! 📋`, 'Tersalin')
}

const testOAuthToken = async () => {
  if (!settings.value.client_id || !settings.value.client_secret || !settings.value.refresh_token) {
    showWarning('Silakan masukkan Client ID, Client Secret, dan Refresh Token terlebih dahulu sebelum menguji koneksi.', 'Kredensial Belum Lengkap')
    return
  }
  isTestingToken.value = true
  try {
    // Simpan input kredensial terbaru terlebih dahulu sebelum memaksa refresh token
    await $fetch(`${apiBase}/youtube/settings`, {
      method: 'POST',
      body: {
        client_id: settings.value.client_id.trim(),
        client_secret: settings.value.client_secret.trim(),
        refresh_token: settings.value.refresh_token.trim(),
        auto_refresh_enabled: settings.value.auto_refresh_enabled || '1'
      }
    })
    await $fetch(`${apiBase}/youtube/refresh-token`, {
      method: 'POST'
    })
    await fetchSettings()
    showSuccess('Kredensial OAuth valid dan Access Token aktif berhasil diperbarui dari Google! 🚀', 'Koneksi Berhasil')
  } catch (err) {
    await fetchSettings()
    showError('Uji token gagal: ' + (err?.data?.detail || err.message), 'Token Tidak Valid')
  } finally {
    isTestingToken.value = false
  }
}

const openFolderBrowser = async (targetPath = '') => {
  folderModal.show = true
  folderModal.loading = true
  try {
    const query = targetPath ? `?path=${encodeURIComponent(targetPath)}` : ''
    const res = await $fetch(`${apiBase}/youtube/browse${query}`)
    folderModal.current_path = res.current_path || ''
    folderModal.parent_path = res.parent_path || null
    folderModal.video_count = res.video_count || 0
    folderModal.roots = res.roots || []
    folderModal.folders = res.folders || []
  } catch (err) {
    showError('Gagal membuka direktori server: ' + (err?.data?.detail || err.message), 'Gagal Browse')
  } finally {
    folderModal.loading = false
  }
}

const confirmSelectedServerFolder = async () => {
  if (!folderModal.current_path) return
  settings.value.scheduler_folder = folderModal.current_path
  folderModal.show = false
  await saveSchedulerSettings()
}

const handleLocalFolderPicked = (e) => {
  const fileList = Array.from(e.target.files || [])
  const videoExts = ['.mp4', '.mov', '.mkv', '.webm', '.avi', '.ts', '.flv']
  const videosOnly = fileList.filter((f) => {
    const lower = f.name.toLowerCase()
    return videoExts.some((ext) => lower.endsWith(ext))
  })
  if (videosOnly.length === 0) {
    localFolderFiles.value = []
    localFolderName.value = ''
    showWarning('Tidak ada berkas video (.mp4, .mov, .mkv, dll.) di dalam folder PC yang dipilih.', 'Tidak Ada Video')
    return
  }
  const firstRel = videosOnly[0].webkitRelativePath || videosOnly[0].name
  localFolderName.value = firstRel.includes('/') ? firstRel.split('/')[0] : 'Folder Lokal'
  localFolderFiles.value = videosOnly.map((f, idx) => ({
    key: `${f.name}-${f.size}-${idx}`,
    name: f.name,
    size: f.size,
    relativePath: f.webkitRelativePath || f.name,
    file: f,
    uploading: false,
    uploaded: false
  }))
  showSuccess(`Ditemukan ${localFolderFiles.value.length} video di folder PC "${localFolderName.value}".`, 'Folder Lokal Siap')
}

const uploadServerFile = async (f) => {
  if (!f?.filePath || uploadingItemPath.value) return
  uploadingItemPath.value = f.filePath
  try {
    const res = await $fetch(`${apiBase}/youtube/upload-local`, {
      method: 'POST',
      body: {
        file_path: f.filePath,
        privacy: settings.value.default_privacy || 'unlisted',
        category: settings.value.default_category || '28'
      }
    })
    f.isUploaded = true
    await fetchVideos()
    showSuccess(`Video "${res.title || f.fileName}" berhasil diunggah ke YouTube! 🚀`, 'Upload Berhasil')
  } catch (err) {
    showError('Gagal upload file server: ' + (err?.data?.detail || err.message), 'Upload Gagal')
  } finally {
    uploadingItemPath.value = ''
  }
}

const uploadLocalBrowserFile = async (lf) => {
  if (!lf?.file || lf.uploading) return
  lf.uploading = true
  try {
    const cleanName = lf.name.replace(/\.[^/.]+$/, '').replace(/[_-]+/g, ' ').trim()
    const todayStr = new Date().toISOString().slice(0, 10)
    const computedTitle = (settings.value.default_title_format || '{filename}')
      .replaceAll('{filename}', cleanName)
      .replaceAll('{date}', todayStr)
    const computedDesc = (settings.value.default_description || '')
      .replaceAll('{filename}', cleanName)
      .replaceAll('{date}', todayStr)

    const formData = new FormData()
    formData.append('file', lf.file)
    formData.append('title', computedTitle)
    formData.append('description', computedDesc)
    formData.append('tags', settings.value.default_tags || '')
    formData.append('privacy', settings.value.default_privacy || 'unlisted')
    formData.append('category', settings.value.default_category || '28')

    const res = await $fetch(`${apiBase}/youtube/upload-file`, {
      method: 'POST',
      body: formData
    })
    lf.uploaded = true
    await fetchVideos()
    showSuccess(`Video "${res.title || computedTitle}" berhasil diunggah ke YouTube! 🚀`, 'Upload Berhasil')
  } catch (err) {
    showError('Gagal upload dari folder lokal: ' + (err?.data?.detail || err.message), 'Upload Gagal')
  } finally {
    lf.uploading = false
  }
}

const scanFolder = async () => {
  if (!settings.value.scheduler_folder || !settings.value.scheduler_folder.trim()) {
    showWarning('Silakan tentukan path folder terlebih dahulu untuk dipindai.', 'Path Folder Kosong')
    return
  }

  isScanningFolder.value = true
  try {
    const res = await $fetch(`${apiBase}/youtube/scan?folder=${encodeURIComponent(settings.value.scheduler_folder.trim())}`)
    scannedFiles.value = res.files || []
    if (scannedFiles.value.length === 0) {
      showWarning(`Folder "${settings.value.scheduler_folder}" berhasil dipindai, namun tidak ditemukan berkas video (.mp4, .mov, .mkv).`, 'Tidak Ada Video Ditemukan')
    } else {
      showSuccess(`Pemindaian selesai! Ditemukan ${scannedFiles.value.length} berkas video di folder scheduler. 📂`, 'Scan Berhasil')
    }
  } catch (err) {
    showError('Gagal scan folder: ' + (err?.data?.detail || err.message), 'Scan Folder Gagal')
  } finally {
    isScanningFolder.value = false
  }
}

const saveSchedulerSettings = async () => {
  if (!settings.value.scheduler_folder || !settings.value.scheduler_folder.trim()) {
    showWarning('Silakan masukkan path direktori folder scheduler sebelum menyimpan.', 'Path Folder Kosong')
    return
  }

  isSavingScheduler.value = true
  try {
    const cleanPath = settings.value.scheduler_folder.trim()
    settings.value.scheduler_folder = cleanPath
    await $fetch(`${apiBase}/youtube/settings`, {
      method: 'POST',
      body: { scheduler_folder: cleanPath }
    })
    showSuccess('Path folder scheduler berhasil disimpan!', 'Pengaturan Disimpan')
    await scanFolder()
  } catch (err) {
    showError('Gagal menyimpan path scheduler: ' + (err?.data?.detail || err.message), 'Gagal Simpan')
  } finally {
    isSavingScheduler.value = false
  }
}

const copyLink = (url) => {
  navigator.clipboard.writeText(url)
  showSuccess('Link disalin ke clipboard! 📋', 'Tautan Disalin')
}

const formatBytes = (bytes) => {
  if (!bytes) return '0 MB'
  return (bytes / (1024 * 1024)).toFixed(2) + ' MB'
}

const formatTime = (iso) => {
  if (!iso) return '-'
  try {
    return new Date(iso).toLocaleDateString('id-ID', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return iso
  }
}

onMounted(() => {
  fetchVideos()
  fetchSettings()
  fetchSchedulerStatus()
})
</script>
