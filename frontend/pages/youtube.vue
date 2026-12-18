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

          <!-- Tema Konten & Input Judul -->
          <div class="meta-field-group">
            <div class="field-label-line" style="flex-wrap: wrap; gap: 6px;">
              <label class="meta-field-label">
                Judul Video (Otomatis / Smart AI) <span class="text-danger">*</span>
              </label>
              <div style="display: flex; gap: 8px; align-items: center;">
                <select v-model="selectedNiche" class="form-select" style="width: auto; padding: 3px 8px; font-size: 11.5px;" @change="onNicheChanged('upload')">
                  <option v-for="n in youtubeNiches" :key="n.key" :value="n.key">
                    {{ n.label }} ({{ n.sample_channels }})
                  </option>
                </select>
                <button
                  type="button"
                  class="btn-scan-action"
                  style="padding: 4px 10px; font-size: 11.5px;"
                  :disabled="isGeneratingAiTitle"
                  @click="generateUploadTitleNow"
                >
                  <i class="ti ti-loader-2 spin-anim" v-if="isGeneratingAiTitle"></i>
                  <i class="ti ti-sparkles" v-else></i>
                  <span>{{ isGeneratingAiTitle ? 'Meracik...' : 'Racik Judul & Tag Menarik' }}</span>
                </button>
                <span class="char-counter">{{ title.length }}/100</span>
              </div>
            </div>
            <input 
              type="text" 
              v-model="title" 
              maxlength="100" 
              class="meta-text-input" 
              placeholder="Contoh: Merinding! Misteri di Balik Jalan Sunyi..."
            />
          </div>

          <!-- Input Deskripsi -->
          <div class="meta-field-group">
            <div class="field-label-line">
              <label class="meta-field-label">Deskripsi Lengkap</label>
              <div style="display: flex; gap: 10px; align-items: center;">
                <button 
                  type="button" 
                  class="btn-change-template-link" 
                  @click="resetUploadStudioToDefault"
                >
                  <i class="ti ti-rotate"></i> Reset ke Default
                </button>
                <button 
                  type="button" 
                  class="btn-change-template-link" 
                  @click="activeTab = 'settings'"
                >
                  Ubah Template Default
                </button>
              </div>
            </div>
            <textarea 
              v-model="description" 
              rows="6" 
              class="meta-textarea" 
              placeholder="Tuliskan deskripsi video di sini..."
            ></textarea>
          </div>

          <!-- Input Tags (Textarea Lengkap) -->
          <div class="meta-field-group">
            <div class="field-label-line">
              <label class="meta-field-label">Tags Video (Pisahkan dengan tanda koma)</label>
              <button
                type="button"
                class="btn-change-template-link"
                @click="applyCategoryTagsFor('upload')"
              >
                <i class="ti ti-tags"></i> Isi Tag Sesuai Kategori
              </button>
            </div>
            <textarea 
              v-model="tags" 
              rows="3"
              class="meta-textarea" 
              placeholder="sains, teknologi, tutorial, coding, project you..."
            ></textarea>
          </div>

          <!-- Thumbnail Custom / Auto-Extract -->
          <div class="meta-field-group" style="margin-top: 8px; padding: 12px; border-radius: 10px; border: 1px solid var(--border-color); background: rgba(15, 23, 42, 0.02);">
            <div class="field-label-line" style="margin-bottom: 8px;">
              <label class="meta-field-label" style="display: flex; align-items: center; gap: 6px;">
                <i class="ti ti-photo text-primary"></i>
                <span>Thumbnail Video (Opsional / Otomatis)</span>
              </label>
              <select v-model="uploadThumbnailMode" class="form-select" style="width: auto; padding: 4px 10px; font-size: 12px;">
                <option value="auto_frame">🎞️ Auto-Extract Frame Video (FFmpeg)</option>
                <option value="custom_default">🖼️ Gunakan Thumbnail Default Server</option>
                <option value="none">⚪ Biarkan Bawaan YouTube</option>
              </select>
            </div>
            <div style="display: flex; gap: 12px; align-items: center; flex-wrap: wrap;">
              <div v-if="uploadThumbPreview" style="position: relative; width: 140px; height: 79px; border-radius: 8px; overflow: hidden; border: 1px solid var(--border-color);">
                <img :src="uploadThumbPreview" alt="Preview Thumbnail" style="width: 100%; height: 100%; object-fit: cover;" />
              </div>
              <div style="display: flex; flex-direction: column; gap: 6px; flex: 1; min-width: 180px;">
                <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                  <button type="button" class="btn-hero-guide" style="padding: 6px 12px; font-size: 12px;" @click="uploadThumbInputRef?.click()">
                    <i class="ti ti-upload"></i> Pilih Gambar Thumbnail (.jpg / .png)
                  </button>
                  <button v-if="selectedThumbnailFile" type="button" class="btn-hero-guide" style="padding: 6px 10px; font-size: 12px; color: #dc2626;" @click="clearSelectedThumbnail">
                    <i class="ti ti-x"></i> Hapus Gambar
                  </button>
                </div>
                <input ref="uploadThumbInputRef" type="file" accept="image/jpeg,image/png,image/webp" style="display: none;" @change="handleUploadThumbnailPicked" />
                <span class="field-hint">
                  {{ selectedThumbnailFile ? `Terpilih: ${selectedThumbnailFile.name}` : 'Jika tidak memilih gambar, server otomatis mengambil frame video (jika Auto-Extract aktif).' }}
                </span>
              </div>
            </div>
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
            <select v-model="category" class="category-dropdown-select" @change="onCategoryChanged('upload')">
              <option v-for="cat in youtubeCategories" :key="cat.id" :value="cat.id">
                {{ cat.label }}
              </option>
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
              <span v-if="schedulerStatus.owner_username" style="font-size: 12px; color: var(--text-gray);">
                &bull; Akun: <b>@{{ schedulerStatus.owner_username }}</b>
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

              <!-- Pilihan Jam Upload Bebas (Maksimal 10 Jam) -->
              <div class="frequency-section">
                <div class="days-header-row" style="margin-bottom: 8px;">
                  <span class="section-label-bold">
                    Mau Upload di Jam Berapa Saja ({{ uploadTimes.length }}/10):
                  </span>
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
                  <button
                    type="button"
                    class="btn-scan-action"
                    style="padding: 6px 12px; font-size: 12px;"
                    :disabled="uploadTimes.length >= 10"
                    @click="addUploadTime()"
                  >
                    <i class="ti ti-plus"></i> Tambah Jam
                  </button>
                  <span style="font-size: 11px; color: var(--text-gray);">Maksimal 10 jam per hari</span>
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
                  Re-run every (Input Interval Jam / Menit):
                </div>
                <div class="interval-input-row" style="flex-wrap: wrap; gap: 8px;">
                  <input 
                    type="number" 
                    v-model.number="intervalValue" 
                    min="1" 
                    :max="intervalUnit === 'hours' ? 24 : 1440" 
                    class="interval-number-input"
                    @input="syncIntervalFromInput"
                  />
                  <select
                    v-model="intervalUnit"
                    class="form-select"
                    style="width: auto; padding: 6px 12px; font-size: 13px;"
                    @change="syncIntervalFromInput"
                  >
                    <option value="minutes">Menit Sekali</option>
                    <option value="hours">Jam Sekali</option>
                  </select>
                  <span style="font-size: 12px; color: var(--text-gray);">
                    (= {{ intervalMinutes }} menit, batas harian sesuai kuota maks. 10x/hari)
                  </span>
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
                      @click="setIntervalPreset(15, 'minutes')"
                    >
                      15 Menit
                    </button>
                    <button 
                      type="button" 
                      class="quick-minute-pill"
                      :class="{ 'is-active': intervalMinutes === 30 }"
                      @click="setIntervalPreset(30, 'minutes')"
                    >
                      30 Menit
                    </button>
                    <button 
                      type="button" 
                      class="quick-minute-pill"
                      :class="{ 'is-active': intervalMinutes === 60 }"
                      @click="setIntervalPreset(1, 'hours')"
                    >
                      1 Jam
                    </button>
                    <button 
                      type="button" 
                      class="quick-minute-pill"
                      :class="{ 'is-active': intervalMinutes === 120 }"
                      @click="setIntervalPreset(2, 'hours')"
                    >
                      2 Jam
                    </button>
                    <button 
                      type="button" 
                      class="quick-minute-pill"
                      :class="{ 'is-active': intervalMinutes === 240 }"
                      @click="setIntervalPreset(4, 'hours')"
                    >
                      4 Jam
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Daily Limit Section (Input Sendiri Maksimal 10 Kali/Hari) -->
        <div class="daily-limit-section" style="margin-top: 16px;">
          <div>
            <div class="card-title-text" style="font-size: 0.8125rem;">
              Batas Maksimal Upload Per Hari (Input 1 - 10 Kali / Hari):
            </div>
            <div class="card-sub-text" style="margin-top: 2px;">
              Tentukan sendiri berapa kali sehari server boleh upload otomatis (maksimal 10 kali/hari) atau pilih Tanpa Batas.
            </div>
          </div>
          <div class="limit-pills-row" style="flex-wrap: wrap; align-items: center;">
            <div style="display: flex; align-items: center; gap: 6px;">
              <input
                type="number"
                v-model.number="customDailyLimit"
                min="1"
                max="10"
                class="meta-text-input"
                style="width: 78px; padding: 6px 10px; text-align: center; font-weight: 700;"
                @input="applyCustomDailyLimit"
              />
              <span style="font-size: 12px; font-weight: 600;">x / Hari (Maks 10)</span>
            </div>
            <button 
              type="button" 
              class="limit-pill-btn" 
              :class="{ 'is-active': dailyLimit === '1' }"
              @click="selectDailyLimitPreset('1')"
            >
              1x
            </button>
            <button 
              type="button" 
              class="limit-pill-btn" 
              :class="{ 'is-active': dailyLimit === '2' }"
              @click="selectDailyLimitPreset('2')"
            >
              2x
            </button>
            <button 
              type="button" 
              class="limit-pill-btn" 
              :class="{ 'is-active': dailyLimit === '5' }"
              @click="selectDailyLimitPreset('5')"
            >
              5x
            </button>
            <button 
              type="button" 
              class="limit-pill-btn" 
              :class="{ 'is-active': dailyLimit === '10' }"
              @click="selectDailyLimitPreset('10')"
            >
              10x
            </button>
            <button 
              type="button" 
              class="limit-pill-btn" 
              :class="{ 'is-active': dailyLimit === 'unlimited' }"
              @click="selectDailyLimitPreset('unlimited')"
            >
              Tanpa Batas
            </button>
          </div>
        </div>

        <!-- Visibilitas Upload Scheduler (Public / Unlisted / Private) -->
        <div class="daily-limit-section" style="margin-top: 12px;">
          <div>
            <div class="card-title-text" style="font-size: 0.8125rem; display: flex; align-items: center; gap: 6px;">
              <i class="ti ti-eye text-primary"></i>
              <span>Visibilitas Video Saat Auto-Upload Scheduler</span>
            </div>
            <div class="card-sub-text" style="margin-top: 2px;">
              Tentukan apakah video yang dinaikkan otomatis oleh Scheduler berstatus <b>Public</b>, <b>Unlisted</b>, atau <b>Private</b>.
            </div>
          </div>
          <div class="limit-pills-row" style="flex-wrap: wrap; align-items: center;">
            <button
              type="button"
              class="limit-pill-btn"
              :class="{ 'is-active': schedulerPrivacy === 'public' }"
              @click="schedulerPrivacy = 'public'"
            >
              🌐 Public (Publik)
            </button>
            <button
              type="button"
              class="limit-pill-btn"
              :class="{ 'is-active': schedulerPrivacy === 'unlisted' }"
              @click="schedulerPrivacy = 'unlisted'"
            >
              🔗 Unlisted (Link Saja)
            </button>
            <button
              type="button"
              class="limit-pill-btn"
              :class="{ 'is-active': schedulerPrivacy === 'private' }"
              @click="schedulerPrivacy = 'private'"
            >
              🔒 Private (Pribadi)
            </button>
          </div>
        </div>

        <!-- Pengaturan Thumbnail Otomatis Scheduler -->
        <div class="daily-limit-section" style="margin-top: 12px;">
          <div>
            <div class="card-title-text" style="font-size: 0.8125rem; display: flex; align-items: center; gap: 6px;">
              <i class="ti ti-photo text-primary"></i>
              <span>Thumbnail Video Saat Auto-Upload Scheduler</span>
            </div>
            <div class="card-sub-text" style="margin-top: 2px;">
              Jika di folder ada file gambar bernama sama dengan video (misal <code>klip.jpg</code> untuk <code>klip.mp4</code>), otomatis dipakai lebih dulu. Jika tidak, gunakan mode ini:
            </div>
          </div>
          <div class="limit-pills-row" style="flex-wrap: wrap; align-items: center;">
            <button
              type="button"
              class="limit-pill-btn"
              :class="{ 'is-active': schedulerThumbnailMode === 'auto_frame' }"
              @click="schedulerThumbnailMode = 'auto_frame'"
            >
              🎞️ Auto-Frame Video
            </button>
            <button
              type="button"
              class="limit-pill-btn"
              :class="{ 'is-active': schedulerThumbnailMode === 'custom_default' }"
              @click="schedulerThumbnailMode = 'custom_default'"
            >
              🖼️ Thumbnail Default Server
            </button>
            <button
              type="button"
              class="limit-pill-btn"
              :class="{ 'is-active': schedulerThumbnailMode === 'none' }"
              @click="schedulerThumbnailMode = 'none'"
            >
              ⚪ Bawaan YouTube
            </button>
          </div>
        </div>

        <!-- Auto-Hapus File Sudah Upload (>= N Hari) + Sapu Duplikat (Log DB Permanen) -->
        <div class="daily-limit-section" style="margin-top: 12px; background: rgba(239, 68, 68, 0.04); border-color: rgba(239, 68, 68, 0.22);">
          <div style="flex: 1; min-width: 240px;">
            <div class="card-title-text" style="font-size: 0.8125rem; display: flex; align-items: center; gap: 6px;">
              <i class="ti ti-trash-x text-danger"></i>
              <span>Auto-Hapus File Sudah Upload &amp; Sapu Duplikat (Retensi Disk)</span>
            </div>
            <div class="card-sub-text" style="margin-top: 2px;">
              Hapus file video asli dari disk setelah sukses terupload selama N hari (default <b>7 hari / 1 minggu</b>).
              Log di database (<code>youtube_uploads</code>) <b>disimpan permanen</b> agar nama file yang sama tidak pernah terupload 2x dan otomatis tersapu bila dimasukkan ulang.
            </div>
            <div v-if="schedulerStatus.deleted_files_count > 0 || schedulerStatus.last_cleanup_at" class="field-hint" style="margin-top: 4px;">
              Total file tersapu: <b>{{ schedulerStatus.deleted_files_count || 0 }}</b> file
              <span v-if="schedulerStatus.last_cleanup_at">&bull; Cleanup terakhir: {{ formatTime(schedulerStatus.last_cleanup_at) }}</span>
            </div>
          </div>
          <div class="limit-pills-row" style="flex-wrap: wrap; align-items: center; gap: 8px;">
            <div style="display: flex; align-items: center; gap: 6px;">
              <input
                type="number"
                v-model.number="autoDeleteDays"
                min="0"
                max="365"
                class="meta-text-input"
                style="width: 78px; padding: 6px 10px; text-align: center; font-weight: 700;"
              />
              <span style="font-size: 12px; font-weight: 600;">Hari (0 = Off)</span>
            </div>
            <button type="button" class="limit-pill-btn" :class="{ 'is-active': autoDeleteDays === 7 }" @click="autoDeleteDays = 7">7 Hari (1 Minggu)</button>
            <button type="button" class="limit-pill-btn" :class="{ 'is-active': autoDeleteDays === 14 }" @click="autoDeleteDays = 14">14 Hari</button>
            <button type="button" class="limit-pill-btn" :class="{ 'is-active': autoDeleteDays === 30 }" @click="autoDeleteDays = 30">30 Hari</button>
            <button type="button" class="limit-pill-btn" :class="{ 'is-active': autoDeleteDays === 0 }" @click="autoDeleteDays = 0">Nonaktif</button>
            <button
              type="button"
              class="btn-hero-guide"
              style="padding: 6px 12px; font-size: 12px; border-color: rgba(239,68,68,0.4); color: #dc2626;"
              :disabled="isCleaningUpGlobal || autoDeleteDays <= 0"
              @click="cleanupGlobalFilesNow"
            >
              <i class="ti ti-loader-2 spin-anim" v-if="isCleaningUpGlobal"></i>
              <i class="ti ti-broom" v-else></i>
              <span>{{ isCleaningUpGlobal ? 'Menyapu...' : 'Sapu File Lama Sekarang' }}</span>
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

        <!-- MULTI-SCHEDULER YOUTUBE PROFILES (TERHUBUNG KE SMART SCHEDULER) -->
        <div class="card-block-white" style="margin-top: 20px; border: 1px solid rgba(59, 157, 130, 0.25);">
          <div class="card-top-row-spaced" style="flex-wrap: wrap; gap: 12px;">
            <div>
              <div class="card-title-flex">
                <i class="ti ti-layers-intersect text-primary" style="font-size: 1.15rem;"></i>
                <span class="card-title-text">Multi-Scheduler YouTube &amp; Sinkron Smart Scheduler ({{ ytProfiles.length }})</span>
              </div>
              <p class="card-sub-text">
                Buat beberapa scheduler independen dengan folder berbeda, jam &amp; batas berbeda, template judul/deskripsi berbeda, token channel opsional, serta pembersihan file 7 hari otomatis. Semua profil otomatis muncul dan bisa dijalankan dari Smart Scheduler.
              </p>
            </div>
            <div style="display: flex; gap: 8px; flex-wrap: wrap;">
              <NuxtLink to="/scheduler" class="btn-hero-guide" style="padding: 8px 14px; font-size: 12px; text-decoration: none;">
                <i class="ti ti-calendar-time"></i>
                <span>Buka Smart Scheduler</span>
              </NuxtLink>
              <button type="button" class="btn-save-schedule-red" @click="openProfileModal(null)">
                <i class="ti ti-plus"></i>
                <span>Buat Profil Scheduler Baru</span>
              </button>
            </div>
          </div>

          <div v-if="ytProfiles.length === 0" class="empty-state-text" style="margin-top: 14px; padding: 18px;">
            Belum ada profil Multi-Scheduler. Klik <b>"+ Buat Profil Scheduler Baru"</b> jika ingin memantau lebih dari 1 folder / setup channel berbeda sekaligus.
          </div>

          <div v-else style="display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 14px; margin-top: 14px;">
            <div
              v-for="p in ytProfiles"
              :key="p.id"
              class="collapsible-card"
              style="padding: 14px; display: flex; flex-direction: column; gap: 10px;"
              :style="!p.enabled ? 'opacity: 0.72;' : ''"
            >
              <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 10px;">
                <div>
                  <div style="font-weight: 700; font-size: 0.95rem; display: flex; align-items: center; gap: 6px;">
                    <span>{{ p.title }}</span>
                    <span class="status-tag" :class="p.enabled ? 'tag-success' : 'tag-warning'" style="font-size: 10px; padding: 2px 7px;">
                      {{ p.enabled ? 'AKTIF' : 'NONAKTIF' }}
                    </span>
                  </div>
                  <div style="font-size: 12px; color: var(--text-gray); margin-top: 3px; word-break: break-all;">
                    <i class="ti ti-folder"></i> {{ p.folder || 'Folder belum diatur' }}
                  </div>
                </div>
                <label class="switch-toggle" title="Aktif / Nonaktif Profil">
                  <input type="checkbox" :checked="p.enabled" @change="toggleProfileEnabled(p)" />
                  <span class="slider-round"></span>
                </label>
              </div>

              <div style="display: flex; gap: 6px; flex-wrap: wrap; font-size: 11px;">
                <span class="status-tag tag-info" style="padding: 2px 8px;">
                  {{ p.mode === 'asap' ? 'ASAP' : (p.mode === 'periodically' ? `Tiap ${p.interval_minutes}m` : (p.upload_times?.join(', ') || '-')) }}
                </span>
                <span class="status-tag tag-success" style="padding: 2px 8px;">
                  Kuota: {{ p.uploaded_today || 0 }} / {{ p.daily_limit === 'unlimited' ? '∞' : p.daily_limit }} hari ini
                </span>
                <span class="status-tag tag-warning" style="padding: 2px 8px;">
                  {{ p.auto_delete_days > 0 ? `Auto-hapus ${p.auto_delete_days} hari (tersapu: ${p.deleted_files_count || 0})` : 'Auto-hapus: Off' }}
                </span>
                <span class="status-tag" style="padding: 2px 8px; background: rgba(100,116,139,0.12);">
                  {{ p.privacy }} &bull; {{ p.has_custom_token ? 'Token Channel Khusus' : 'Token Global' }}
                </span>
              </div>

              <div v-if="p.last_message" style="font-size: 11.5px; color: var(--text-gray); background: rgba(15,23,42,0.03); padding: 8px 10px; border-radius: 8px; border: 1px solid var(--border-color);">
                <b>Status:</b> {{ p.last_message }}
              </div>

              <div style="display: flex; gap: 6px; flex-wrap: wrap; margin-top: auto; padding-top: 4px;">
                <button
                  type="button"
                  class="btn-scan-action"
                  style="padding: 5px 10px; font-size: 11.5px;"
                  :disabled="runningProfileId === p.id"
                  @click="runProfileNow(p)"
                >
                  <i class="ti ti-loader-2 spin-anim" v-if="runningProfileId === p.id"></i>
                  <i class="ti ti-player-play" v-else></i>
                  <span>{{ runningProfileId === p.id ? 'Jalan...' : 'Jalankan' }}</span>
                </button>
                <button
                  type="button"
                  class="btn-hero-guide"
                  style="padding: 5px 10px; font-size: 11.5px;"
                  :disabled="cleaningProfileId === p.id || p.auto_delete_days <= 0"
                  @click="cleanupProfileNow(p)"
                >
                  <i class="ti ti-broom"></i>
                  <span>Sapu File</span>
                </button>
                <button
                  type="button"
                  class="btn-hero-settings"
                  style="padding: 5px 10px; font-size: 11.5px;"
                  @click="openProfileModal(p)"
                >
                  <i class="ti ti-edit"></i>
                  <span>Edit</span>
                </button>
                <button
                  type="button"
                  class="btn-hero-guide"
                  style="padding: 5px 10px; font-size: 11.5px; color: #dc2626; border-color: rgba(239,68,68,0.35); margin-left: auto;"
                  @click="deleteProfile(p)"
                >
                  <i class="ti ti-trash"></i>
                </button>
              </div>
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
        <input ref="rowThumbInputRef" type="file" accept="image/jpeg,image/png,image/webp" style="display: none;" @change="handleRowThumbnailPicked" />
        <table class="yt-data-table">
          <thead>
            <tr>
              <th>Thumbnail</th>
              <th>Judul Video</th>
              <th>Status Privasi</th>
              <th>Waktu Unggah</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="v in videos" :key="v.id">
              <td style="width: 120px;">
                <img
                  v-if="v.thumbnail_url || v.youtube_id"
                  :src="v.thumbnail_url || `https://i.ytimg.com/vi/${v.youtube_id}/mqdefault.jpg`"
                  alt="Thumbnail"
                  style="width: 106px; height: 60px; object-fit: cover; border-radius: 6px; border: 1px solid var(--border-color); background: #0f172a;"
                />
                <span v-else class="file-size-text">-</span>
              </td>
              <td>
                <div class="file-title-text">{{ v.title }}</div>
                <div class="file-size-text">{{ v.file_name }}</div>
              </td>
              <td>
                <span class="status-tag tag-secondary uppercase" style="font-size: 10px;">{{ v.privacy || v.privacy_status }}</span>
              </td>
              <td style="font-size: 12px;">{{ formatTime(v.created_at) }}</td>
              <td>
                <div style="display: flex; gap: 6px; flex-wrap: wrap;">
                  <button
                    v-if="v.youtube_id"
                    type="button"
                    class="btn-table-action"
                    :disabled="uploadingRowThumbId === v.id"
                    @click="triggerRowThumbnailUpload(v)"
                  >
                    <i class="ti ti-loader-2 spin-anim" v-if="uploadingRowThumbId === v.id"></i>
                    <i class="ti ti-photo-edit" v-else></i>
                    <span>{{ uploadingRowThumbId === v.id ? 'Upload...' : 'Ganti Thumbnail' }}</span>
                  </button>
                  <a :href="v.video_url || `https://youtu.be/${v.youtube_id}`" target="_blank" class="btn-table-action">
                    <i class="ti ti-external-link"></i> Buka
                  </a>
                </div>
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
        <div class="card-header-between" style="flex-wrap: wrap; gap: 10px;">
          <div class="card-header-info">
            <div class="card-title-row">
              <i class="ti ti-sparkles text-amber text-lg"></i>
              <span class="card-title-text">Kustomisasi Default Judul, Deskripsi &amp; Tags</span>
            </div>
            <p class="card-sub-text">
              Atur format template bawaan (bersih tanpa link Clipper eksternal). Gunakan <b>Reset ke Default</b> untuk mengisi format standar &amp; tags lengkap sesuai kategori pilihan.
            </p>
          </div>
          <div style="display: flex; gap: 8px; flex-wrap: wrap;">
            <button
              type="button"
              class="btn-hero-guide"
              :disabled="isResettingTemplate"
              @click="resetTemplateToDefaults"
            >
              <i class="ti ti-loader-2 spin-anim" v-if="isResettingTemplate"></i>
              <i class="ti ti-rotate" v-else></i>
              <span>{{ isResettingTemplate ? 'Mereset...' : 'Reset ke Default' }}</span>
            </button>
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
        </div>

        <div class="meta-field-group">
          <label class="meta-field-label">Format Judul Default</label>
          <input 
            type="text" 
            v-model="settings.default_title_format" 
            class="meta-text-input" 
            placeholder="{filename}"
          />
          <span class="field-hint">Placeholder tersedia: <code class="text-danger">{filename}</code> <code class="text-danger">{date}</code></span>
        </div>

        <div class="meta-field-group">
          <label class="meta-field-label">Template Deskripsi Default</label>
          <textarea 
            v-model="settings.default_description" 
            rows="7" 
            class="meta-textarea font-mono" 
            placeholder="🎬 PROJECT YOU - KONTEN &amp; MEDIA..."
          ></textarea>
          <span class="field-hint">Placeholder: <code class="text-danger">{filename}</code> <code class="text-danger">{date}</code></span>
        </div>

        <div class="meta-field-group">
          <div class="field-label-line">
            <label class="meta-field-label">Default Tags Lengkap Sesuai Kategori (Pisahkan dengan koma)</label>
            <button
              type="button"
              class="btn-change-template-link"
              @click="applyCategoryTagsFor('settings')"
            >
              <i class="ti ti-tags"></i> Isi Tag Lengkap Kategori Ini
            </button>
          </div>
          <textarea 
            v-model="settings.default_tags" 
            rows="3"
            class="meta-textarea" 
            placeholder="sains, teknologi, tutorial, coding, programming, ..."
          ></textarea>
        </div>

        <!-- 2 Columns: Default Visibilitas & Kategori -->
        <div class="two-field-grid" style="margin-top: 14px;">
          <div class="meta-field-group">
            <label class="meta-field-label font-semibold">Visibilitas Default Video</label>
            <select v-model="settings.default_privacy" class="form-select">
              <option value="public">🌐 Public (Publik - Terbuka untuk umum)</option>
              <option value="unlisted">🔒 Unlisted (Hanya yang punya link)</option>
              <option value="private">👁️ Private (Pribadi - Hanya Anda)</option>
            </select>
            <span class="field-hint">Visibilitas bawaan untuk Upload Studio &amp; profil baru.</span>
          </div>

          <div class="meta-field-group">
            <label class="meta-field-label font-semibold">Kategori Resmi YouTube Default</label>
            <select v-model="settings.default_category" class="form-select" @change="onCategoryChanged('settings')">
              <option v-for="cat in youtubeCategories" :key="cat.id" :value="cat.id">
                {{ cat.label }} ({{ cat.id }})
              </option>
            </select>
            <span class="field-hint">Kategori API YouTube resmi (disarankan disesuaikan dengan Tema/Niche di bawah).</span>
          </div>
        </div>

        <!-- Tema Konten / Niche Default + AI Gemini Title Generator + Custom Kategori -->
        <div style="margin-top: 16px; padding-top: 16px; border-top: 1px dashed var(--border-color); display: flex; flex-direction: column; gap: 14px;">
          <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
            <div>
              <div class="card-title-text" style="font-size: 0.9rem; display: flex; align-items: center; gap: 6px;">
                <i class="ti ti-sparkles text-primary"></i>
                <span>Judul Otomatis Menarik (Gemini AI + Smart Rule Lokal) &amp; Tema Konten</span>
              </div>
              <p class="card-sub-text">
                Sesuaikan gaya judul/deskripsi/tag dengan jenis video Anda (Shorts, Lucu, Horor, Touring, Kuliner, Musik Misteri, Nusantara, atau Diskusi).
                Jika Gemini API Key kosong atau limit (429), sistem <b>otomatis fallback ke Smart Rule Lokal (Gratis)</b>.
              </p>
            </div>
            <button type="button" class="btn-hero-guide" style="padding: 6px 12px; font-size: 12px;" @click="showCustomNicheForm = !showCustomNicheForm">
              <i class="ti ti-plus"></i> {{ showCustomNicheForm ? 'Tutup Form Tema Custom' : 'Tambah Tema/Kategori Custom' }}
            </button>
          </div>

          <!-- Form Tambah Tema/Kategori Custom -->
          <div v-if="showCustomNicheForm" style="padding: 14px; border-radius: 10px; border: 1px solid rgba(59, 157, 130, 0.3); background: rgba(59, 157, 130, 0.04); display: flex; flex-direction: column; gap: 10px;">
            <div style="font-weight: 700; font-size: 0.85rem;">Tambah Tema / Kategori Konten Custom Baru</div>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px;">
              <div class="meta-field-group">
                <label class="meta-field-label">Nama Tema / Kategori</label>
                <input type="text" v-model="customNicheForm.label" placeholder="Misal: Podcast Bisnis / Mancing" class="meta-text-input" />
              </div>
              <div class="meta-field-group">
                <label class="meta-field-label">Kategori Resmi YouTube</label>
                <select v-model="customNicheForm.youtube_category_id" class="form-select">
                  <option v-for="cat in youtubeCategories" :key="cat.id" :value="cat.id">{{ cat.label }}</option>
                </select>
              </div>
              <div class="meta-field-group">
                <label class="meta-field-label">Gaya Hook Judul</label>
                <select v-model="customNicheForm.tone" class="form-select">
                  <option value="diskusi">Diskusi / Opini / Bedah Isu</option>
                  <option value="horor">Horor &amp; Misteri (Bikin Merinding)</option>
                  <option value="lucu">Hiburan Lucu / Kocak</option>
                  <option value="touring">Touring / Ride / Jalan-Jalan</option>
                  <option value="kuliner">Kuliner / Review Makanan</option>
                  <option value="storytelling">Storytelling / Nusantara</option>
                  <option value="musik">Musik / Audio Ambience</option>
                  <option value="spontan">Shorts / Klip Spontan</option>
                </select>
              </div>
              <div class="meta-field-group">
                <label class="meta-field-label">Contoh Nama Channel (Opsional)</label>
                <input type="text" v-model="customNicheForm.sample_channels" placeholder="Misal: Channel Baru Saya" class="meta-text-input" />
              </div>
            </div>
            <div class="meta-field-group">
              <label class="meta-field-label">Tags Lengkap Tema Ini (Pisahkan dengan koma)</label>
              <textarea v-model="customNicheForm.tags" rows="2" class="meta-textarea" placeholder="mancing, spot mancing, strike babon, ..."></textarea>
            </div>
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;">
              <label style="display: flex; align-items: center; gap: 6px; font-size: 12.5px; cursor: pointer;">
                <input type="checkbox" v-model="customNicheForm.auto_shorts" />
                <span>Otomatis tandai sebagai Video Shorts (#Shorts)</span>
              </label>
              <button type="button" class="btn-scan-action" style="padding: 6px 14px; font-size: 12px;" @click="saveCustomNicheWithConfirm">
                <i class="ti ti-device-floppy"></i> Simpan Tema Custom
              </button>
            </div>
          </div>

          <div class="two-field-grid">
            <div class="meta-field-group">
              <label class="meta-field-label font-semibold">Tema / Niche Konten Bawaan</label>
              <select v-model="settings.default_niche" class="form-select" @change="onNicheChanged('settings')">
                <option v-for="n in youtubeNiches" :key="n.key" :value="n.key">
                  {{ n.label }} — ({{ n.sample_channels }}) {{ n.is_custom ? '[Custom]' : '' }}
                </option>
              </select>
              <div v-if="currentSelectedSettingsNiche?.is_custom" style="margin-top: 4px;">
                <button type="button" class="btn-change-template-link text-danger" @click="deleteCustomNicheWithConfirm(currentSelectedSettingsNiche.key)">
                  <i class="ti ti-trash"></i> Hapus Tema Custom Ini
                </button>
              </div>
              <span class="field-hint">Memilih tema otomatis menyarankan Kategori &amp; Tags lengkap sesuai konten.</span>
            </div>

            <div class="meta-field-group">
              <label class="meta-field-label font-semibold">Mode Pembentuk Judul Menarik</label>
              <select v-model="settings.ai_title_mode" class="form-select">
                <option value="hybrid">✨ Hybrid (Gemini LLM + Fallback Smart Lokal)</option>
                <option value="local">⚡ Smart Rule Lokal Saja (100% Gratis Tanpa API Key)</option>
                <option value="gemini">🤖 Gemini AI Utama (+ Fallback Lokal jika error)</option>
                <option value="off">📝 Nonaktif (Gunakan Nama File / Format Mentah)</option>
              </select>
              <span class="field-hint">Otomatis mendeteksi video Shorts (&le; 60 detik / vertikal) via FFprobe untuk tag #Shorts.</span>
            </div>
          </div>

          <div class="two-field-grid">
            <div class="meta-field-group">
              <label class="meta-field-label font-semibold">Gemini API Key (Opsional — Gratis Free Tier di Google AI Studio)</label>
              <input
                type="password"
                v-model="settings.gemini_api_key"
                placeholder="AIzaSy... (opsional; kosong = pakai Smart Rule Lokal)"
                class="meta-text-input font-mono"
                autocomplete="off"
              />
              <span class="field-hint">
                Buat API key gratis di <a href="https://aistudio.google.com/apikey" target="_blank" class="text-primary">aistudio.google.com</a> (1–10 video/hari aman dalam Free Tier).
              </span>
            </div>

            <div class="meta-field-group">
              <label class="meta-field-label font-semibold">Model Gemini &amp; Uji Preview Judul</label>
              <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                <input
                  type="text"
                  v-model="settings.gemini_model"
                  list="geminiModelOptions"
                  placeholder="gemini-2.5-flash-lite"
                  class="meta-text-input font-mono"
                  style="flex: 1; min-width: 170px;"
                />
                <datalist id="geminiModelOptions">
                  <option value="gemini-2.5-flash-lite" />
                  <option value="gemini-2.5-flash" />
                  <option value="gemini-2.0-flash" />
                </datalist>
                <button type="button" class="btn-hero-guide" style="white-space: nowrap;" :disabled="isTestingAiTitle" @click="testSampleAiTitle">
                  <i class="ti ti-loader-2 spin-anim" v-if="isTestingAiTitle"></i>
                  <i class="ti ti-wand" v-else></i>
                  <span>Tes Racik Judul</span>
                </button>
              </div>
              <div v-if="sampleAiPreview" style="margin-top: 6px; padding: 8px 10px; border-radius: 8px; background: rgba(59,157,130,0.08); font-size: 12px;">
                <div><b>Hasil ({{ sampleAiPreview.source }}):</b> {{ sampleAiPreview.title }}</div>
                <div v-if="sampleAiPreview.ai_warning" class="text-danger" style="font-size: 11px; margin-top: 2px;">{{ sampleAiPreview.ai_warning }}</div>
              </div>
            </div>
          </div>
        </div>

        <!-- Thumbnail Default & Mode Thumbnail -->
        <div class="two-field-grid" style="margin-top: 14px; padding-top: 14px; border-top: 1px dashed var(--border-color);">
          <div class="meta-field-group">
            <label class="meta-field-label font-semibold">Mode Thumbnail Bawaan</label>
            <select v-model="settings.default_thumbnail_mode" class="form-select">
              <option value="auto_frame">🎞️ Auto-Extract Frame Video (FFmpeg - Rekomendasi)</option>
              <option value="custom_default">🖼️ Gunakan Gambar Thumbnail Default Server</option>
              <option value="none">⚪ Biarkan Bawaan YouTube (Tanpa Custom Upload)</option>
            </select>
            <span class="field-hint">Otomatis dipasang ke YouTube langsung setelah upload video selesai.</span>
          </div>

          <div class="meta-field-group">
            <label class="meta-field-label font-semibold">Gambar Thumbnail Default (Opsional / Fallback)</label>
            <div style="display: flex; gap: 10px; align-items: center; flex-wrap: wrap;">
              <img
                v-if="defaultThumbPreviewUrl"
                :src="defaultThumbPreviewUrl"
                alt="Thumbnail Default"
                style="width: 96px; height: 54px; object-fit: cover; border-radius: 6px; border: 1px solid var(--border-color);"
              />
              <button type="button" class="btn-hero-guide" style="padding: 7px 12px; font-size: 12px;" :disabled="isUploadingDefaultThumb" @click="defaultThumbInputRef?.click()">
                <i class="ti ti-loader-2 spin-anim" v-if="isUploadingDefaultThumb"></i>
                <i class="ti ti-photo-up" v-else></i>
                <span>{{ isUploadingDefaultThumb ? 'Mengupload...' : 'Upload Thumbnail Default (.jpg / .png)' }}</span>
              </button>
              <input ref="defaultThumbInputRef" type="file" accept="image/jpeg,image/png,image/webp" style="display: none;" @change="handleDefaultThumbPicked" />
            </div>
            <span class="field-hint">{{ settings.default_thumbnail_path ? 'Gambar default tersimpan di server.' : 'Belum ada gambar default yang diupload.' }}</span>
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

    <!-- MODAL BUAT / EDIT PROFIL MULTI-SCHEDULER YOUTUBE -->
    <div v-if="profileModalOpen" class="modal-backdrop" @click.self="profileModalOpen = false">
      <div class="modal-box" style="max-width: 720px; width: 96%; max-height: 92vh; overflow-y: auto;">
        <div class="modal-header">
          <h3 class="modal-title">
            <i class="ti ti-layers-intersect text-primary"></i>
            {{ editingProfileId ? 'Edit Profil Multi-Scheduler YouTube' : 'Buat Profil Multi-Scheduler YouTube' }}
          </h3>
          <button type="button" class="btn-close" @click="profileModalOpen = false">&times;</button>
        </div>

        <form @submit.prevent="saveProfileWithConfirm" class="modal-form" style="gap: 12px;">
          <div style="display: grid; grid-template-columns: 1fr auto; gap: 12px; align-items: end;">
            <div class="meta-field-group">
              <label class="meta-field-label">Nama Profil Scheduler</label>
              <input type="text" v-model="profileForm.title" required placeholder="Misal: Channel Shorts / Folder ROGER" class="meta-text-input" />
            </div>
            <label style="display: flex; align-items: center; gap: 8px; padding-bottom: 8px; cursor: pointer; font-size: 13px; font-weight: 600;">
              <input type="checkbox" v-model="profileForm.enabled" />
              <span>Aktifkan Scheduler Ini</span>
            </label>
          </div>

          <div class="meta-field-group">
            <label class="meta-field-label">Direktori Folder Video Profil Ini (Linux / Docker)</label>
            <div style="display: flex; gap: 8px;">
              <input type="text" v-model="profileForm.folder" required placeholder="/media/youtube/ROGER" class="meta-text-input" />
              <button type="button" class="btn-hero-guide" style="white-space: nowrap;" @click="openFolderBrowser(profileForm.folder, 'profile')">
                <i class="ti ti-folder-search"></i> Browse Server
              </button>
            </div>
          </div>

          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px;">
            <div class="meta-field-group">
              <label class="meta-field-label">Mode Jadwal</label>
              <select v-model="profileForm.mode" class="form-select">
                <option value="asap">As Soon as Possible</option>
                <option value="specific_days">Hari &amp; Jam Tertentu</option>
                <option value="periodically">Berkala (Interval)</option>
              </select>
            </div>
            <div class="meta-field-group">
              <label class="meta-field-label">Kuota Harian (1-10 / Unlimited)</label>
              <select v-model="profileForm.daily_limit" class="form-select">
                <option v-for="n in 10" :key="n" :value="String(n)">{{ n }}x Video / Hari</option>
                <option value="unlimited">Tanpa Batas</option>
              </select>
            </div>
            <div class="meta-field-group">
              <label class="meta-field-label">Auto-Hapus File Sudah Upload</label>
              <div style="display: flex; align-items: center; gap: 6px;">
                <input type="number" v-model.number="profileForm.auto_delete_days" min="0" max="365" class="meta-text-input" style="width: 80px; text-align: center;" />
                <span style="font-size: 12px;">Hari (0=Off)</span>
              </div>
            </div>
          </div>

          <div v-if="profileForm.mode === 'specific_days'" style="padding: 10px; border-radius: 8px; border: 1px solid var(--border-color); background: rgba(15,23,42,0.02); display: flex; flex-direction: column; gap: 10px;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;">
              <span class="meta-field-label" style="margin: 0;">Hari Aktif:</span>
              <select v-model="profileForm.timezone_offset" class="form-select" style="width: auto; padding: 4px 10px; font-size: 12px;">
                <option value="7">WIB (UTC+7)</option>
                <option value="8">WITA (UTC+8)</option>
                <option value="9">WIT (UTC+9)</option>
                <option value="0">UTC (UTC+0)</option>
              </select>
            </div>
            <div style="display: flex; gap: 6px; flex-wrap: wrap;">
              <button
                v-for="d in daysList"
                :key="d.key"
                type="button"
                class="limit-pill-btn"
                :class="{ 'is-active': profileForm.active_days.includes(d.key) }"
                @click="toggleProfileDay(d.key)"
              >
                {{ d.label }}
              </button>
            </div>
            <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
              <input type="time" v-model="profileNewTime" class="meta-text-input" style="width: 135px;" />
              <button type="button" class="btn-scan-action" style="padding: 6px 12px; font-size: 12px;" :disabled="profileForm.upload_times.length >= 10" @click="addProfileTime">
                <i class="ti ti-plus"></i> Tambah Jam ({{ profileForm.upload_times.length }}/10)
              </button>
            </div>
            <div style="display: flex; gap: 6px; flex-wrap: wrap;">
              <span v-for="t in profileForm.upload_times" :key="t" class="status-tag tag-success" style="display: inline-flex; align-items: center; gap: 5px; padding: 4px 8px; font-size: 12px;">
                <b>{{ t }}</b>
                <button type="button" @click="profileForm.upload_times = profileForm.upload_times.filter(x => x !== t)" style="background:none;border:none;color:inherit;cursor:pointer;font-weight:700;">&times;</button>
              </span>
            </div>
          </div>

          <div v-if="profileForm.mode === 'periodically'" style="display: flex; gap: 10px; align-items: center; padding: 10px; border-radius: 8px; border: 1px solid var(--border-color);">
            <span class="meta-field-label" style="margin: 0;">Setiap:</span>
            <input type="number" v-model.number="profileIntervalVal" min="1" max="1440" class="meta-text-input" style="width: 90px;" />
            <select v-model="profileIntervalUnit" class="form-select" style="width: auto;">
              <option value="minutes">Menit</option>
              <option value="hours">Jam</option>
            </select>
          </div>

          <div style="display: grid; grid-template-columns: 1fr; gap: 10px;">
            <div class="meta-field-group">
              <label class="meta-field-label">Format Judul Video (isi <code>{filename}</code> atau <code>{smart_title}</code>)</label>
              <input type="text" v-model="profileForm.title_format" placeholder="{filename} atau {smart_title}" class="meta-text-input" />
            </div>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px;">
            <div class="meta-field-group">
              <label class="meta-field-label">Tema / Niche Konten</label>
              <select v-model="profileForm.niche" class="form-select" @change="onNicheChanged('profile')">
                <option v-for="n in youtubeNiches" :key="n.key" :value="n.key">
                  {{ n.label }} ({{ n.sample_channels }})
                </option>
              </select>
            </div>
            <div class="meta-field-group">
              <label class="meta-field-label">Kategori Resmi YouTube</label>
              <select v-model="profileForm.category" class="form-select" @change="onCategoryChanged('profile')">
                <option v-for="cat in youtubeCategories" :key="cat.id" :value="cat.id">
                  {{ cat.label }} ({{ cat.id }})
                </option>
              </select>
            </div>
            <div class="meta-field-group">
              <label class="meta-field-label">Mode Judul Otomatis</label>
              <select v-model="profileForm.ai_title_mode" class="form-select">
                <option value="hybrid">✨ Hybrid (Gemini + Lokal)</option>
                <option value="local">⚡ Smart Rule Lokal</option>
                <option value="gemini">🤖 Gemini Utama</option>
                <option value="off">📝 Nama File Asli</option>
              </select>
            </div>
            <div class="meta-field-group">
              <label class="meta-field-label">Visibilitas</label>
              <select v-model="profileForm.privacy" class="form-select">
                <option value="public">Publik (Public)</option>
                <option value="unlisted">Tidak Publik (Unlisted)</option>
                <option value="private">Pribadi (Private)</option>
              </select>
            </div>
          </div>

          <div class="meta-field-group">
            <label class="meta-field-label">Deskripsi Template Profil</label>
            <textarea v-model="profileForm.description" rows="2" class="meta-text-input" placeholder="Gunakan {filename} dan {date}"></textarea>
          </div>

          <div class="meta-field-group">
            <label class="meta-field-label">Mode Thumbnail Profil Ini</label>
            <select v-model="profileForm.thumbnail_mode" class="form-select">
              <option value="auto_frame">🎞️ Auto-Frame Video (FFmpeg) / Gambar Sidecar</option>
              <option value="custom_default">🖼️ Gunakan Thumbnail Default Server</option>
              <option value="none">⚪ Bawaan YouTube</option>
            </select>
          </div>

          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
            <div class="meta-field-group">
              <div class="field-label-line">
                <label class="meta-field-label">Tags Profil (pisahkan koma)</label>
                <button type="button" class="btn-change-template-link" style="font-size: 11px;" @click="applyCategoryTagsFor('profile')">
                  <i class="ti ti-tags"></i> Tag Kategori
                </button>
              </div>
              <textarea v-model="profileForm.tags" rows="2" placeholder="sains, teknologi, shorts, ..." class="meta-textarea"></textarea>
            </div>
            <div class="meta-field-group">
              <label class="meta-field-label">Refresh Token Channel Khusus (Opsional)</label>
              <input type="text" v-model="profileForm.refresh_token" placeholder="Kosongkan untuk pakai OAuth Global" class="meta-text-input font-mono" />
            </div>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="profileModalOpen = false">Batal</button>
            <button type="submit" class="btn btn-primary" :disabled="isSavingProfile">
              <i class="ti ti-device-floppy"></i>
              <span>{{ isSavingProfile ? 'Menyimpan...' : 'Simpan Profil Scheduler' }}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'

const { showSuccess, showError, showWarning, showConfirm } = useAlertPopup()
const { apiFetch } = useApi()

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
  target: 'global',
  current_path: '',
  parent_path: null,
  video_count: 0,
  roots: [],
  folders: []
})

const autoDeleteDays = ref(7)
const isCleaningUpGlobal = ref(false)
const ytProfiles = ref([])
const profileModalOpen = ref(false)
const editingProfileId = ref(null)
const isSavingProfile = ref(false)
const runningProfileId = ref(null)
const cleaningProfileId = ref(null)
const profileNewTime = ref('19:00')
const profileIntervalVal = ref(30)
const profileIntervalUnit = ref('minutes')
const profileForm = reactive({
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
  privacy: 'unlisted',
  category: '28',
  niche: 'diskusi_kritis',
  ai_title_mode: 'hybrid',
  thumbnail_mode: 'auto_frame',
  refresh_token: ''
})

const selectedNiche = ref('diskusi_kritis')
const youtubeNiches = ref([])
const isGeneratingAiTitle = ref(false)
const isTestingAiTitle = ref(false)
const sampleAiPreview = ref(null)
const showCustomNicheForm = ref(false)
const customNicheForm = reactive({
  label: '',
  youtube_category_id: '24',
  tone: 'diskusi',
  auto_shorts: false,
  sample_channels: '',
  tags: ''
})

const uploadThumbInputRef = ref(null)
const selectedThumbnailFile = ref(null)
const uploadThumbPreview = ref('')
const uploadThumbnailMode = ref('auto_frame')
const schedulerThumbnailMode = ref('auto_frame')
const defaultThumbInputRef = ref(null)
const isUploadingDefaultThumb = ref(false)
const defaultThumbPreviewUrl = ref('')
const rowThumbInputRef = ref(null)
const targetRowForThumb = ref(null)
const uploadingRowThumbId = ref(null)

const isScanningFolder = ref(false)
const isSavingTemplate = ref(false)
const isResettingTemplate = ref(false)
const isSavingOAuth = ref(false)
const isSavingScheduler = ref(false)
const isTestingToken = ref(false)

const jobMode = ref('asap')
const dailyLimit = ref('2')
const customDailyLimit = ref(2)
const schedulerPrivacy = ref('public')
const autoSchedulerActive = ref(false)
const isDriveOpen = ref(false)
const isRunningSchedulerNow = ref(false)
const timezoneOffset = ref('7')
const newUploadTime = ref('19:00')
const uploadTimes = ref(['09:00', '17:00'])
const quickHourPresets = ['08:00', '12:00', '15:00', '17:00', '19:00', '21:00']
const intervalMinutes = ref(30)
const intervalValue = ref(30)
const intervalUnit = ref('minutes')

const schedulerStatus = reactive({
  enabled: false,
  is_busy: false,
  status: 'idle',
  message: '',
  owner_username: '',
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

const youtubeCategories = ref([
  { id: '28', label: 'Sains & Teknologi (Science & Technology)' },
  { id: '27', label: 'Pendidikan & Tutorial (Education)' },
  { id: '22', label: 'Orang & Blog (People & Blogs)' },
  { id: '24', label: 'Hiburan (Entertainment)' },
  { id: '26', label: 'Panduan & Gaya Hidup (Howto & Style)' },
  { id: '25', label: 'Berita & Politik (News & Politics)' },
  { id: '20', label: 'Game & Gaming (Gaming)' },
  { id: '10', label: 'Musik (Music)' },
  { id: '23', label: 'Komedi (Comedy)' },
  { id: '17', label: 'Olahraga (Sports)' },
  { id: '1', label: 'Film & Animasi (Film & Animation)' },
  { id: '19', label: 'Perjalanan & Acara (Travel & Events)' },
  { id: '15', label: 'Hewan Peliharaan (Pets & Animals)' },
  { id: '2', label: 'Otomotif & Kendaraan (Autos & Vehicles)' }
])

const categoryDefaultTags = ref({
  '28': 'sains, teknologi, tutorial, coding, programming, software, ai, otomatisasi, review teknologi, tips komputer, gadget, inovasi digital, tech indonesia, project you',
  '27': 'edukasi, pendidikan, belajar, tutorial, cara membuat, materi pembelajaran, ilmu pengetahuan, tips belajar, kursus online, kuliah, pembahasan lengkap, penjelasan, project you',
  '22': 'vlog, daily vlog, keseharian, podcast, diskusi, cerita, opini, sharing, konten kreator, aktivitas harian, kisah inspiratif, lifestyle, obrolan santai, project you',
  '24': 'hiburan, entertainment, seruseruan, acara, highlights, viral, trending, obrolan seru, reaction, kompilasi, podcast hiburan, tontonan menarik, shorts',
  '26': 'panduan, howto, tips dan trik, diy, tutorial praktis, step by step, cara mudah, life hacks, gaya hidup, rekomendasi, review produk, solusi praktis',
  '25': 'berita, politik, diskusi publik, opini, analisis, isu terkini, kajian mendalam, wawasan kebangsaan, informasi terbaru, komentar, indonesia, sosial',
  '20': 'gaming, gameplay, walkthrough, mabar, highlights game, esports, gamer indonesia, tips main game, review game, live stream clips, ranked, shorts gaming',
  '10': 'musik, lagu, cover lagu, instrumental, audio santai, lofi, playlist musik, musisi indonesia, remix, soundscape, music video, hiburan musik',
  '23': 'komedi, lucu, ngakak, humor, standup comedy, parodi, sketsa lucu, meme, hiburan komedi, reaction lucu, cerita lucu, shorts komedi',
  '17': 'olahraga, sports, highlights pertandingan, fitness, workout, latihan fisik, kesehatan, sepakbola, bulutangkis, tips olahraga, motivasi olahraga',
  '1': 'film, animasi, short movie, sinematik, review film, alur cerita, storytelling, editing video, videografi, karya kreatif, behind the scenes',
  '19': 'travel, wisata, jalan jalan, vlog perjalanan, destinasi wisata, kuliner nusantara, petualangan, eksplorasi alam, review tempat, liburan keluarga',
  '15': 'hewan peliharaan, kucing lucu, anjing, pecinta hewan, perawatan hewan, edukasi hewan, momen menggemaskan, video hewan, shorts hewan',
  '2': 'otomotif, mobil, motor, review kendaraan, modifikasi, tips otomotif, perawatan mesin, test drive, touring motor, otomotif indonesia'
})

const CLEAN_DEFAULT_DESCRIPTION = `🎬 PROJECT YOU - KONTEN & MEDIA\nTanggal: {date}\nFile: {filename}\n\n📌 VIDEO HIGHLIGHTS:\n- Konten rekaman video studio dan otomatisasi rumah\n- Diproduksi dengan Project YOU\n\n🚀 Project YOU Media & Automation Hub`

const settings = ref({
  client_id: '',
  client_secret: '',
  refresh_token: '',
  token_expiry: '0',
  auto_refresh_enabled: '1',
  last_refresh_at: '',
  last_refresh_error: '',
  default_title_format: '{filename}',
  default_description: CLEAN_DEFAULT_DESCRIPTION,
  default_tags: categoryDefaultTags.value['28'],
  default_privacy: 'unlisted',
  default_category: '28',
  default_niche: 'diskusi_kritis',
  ai_title_mode: 'hybrid',
  gemini_api_key: '',
  gemini_model: 'gemini-2.5-flash-lite',
  default_thumbnail_mode: 'auto_frame',
  default_thumbnail_path: '',
  scheduler_privacy: 'public',
  scheduler_thumbnail_mode: 'auto_frame',
  scheduler_folder: '/media/youtube',
  gdrive_folder_id: ''
})

const isPresetOrEmptyTags = (currentVal) => {
  const norm = (currentVal || '').trim()
  if (!norm) return true
  return Object.values(categoryDefaultTags.value).some(v => v.trim() === norm)
}

const onCategoryChanged = (scope) => {
  if (scope === 'settings') {
    if (isPresetOrEmptyTags(settings.value.default_tags)) {
      settings.value.default_tags = categoryDefaultTags.value[settings.value.default_category] || ''
    }
  } else if (scope === 'upload') {
    if (isPresetOrEmptyTags(tags.value)) {
      tags.value = categoryDefaultTags.value[category.value] || ''
    }
  } else if (scope === 'profile') {
    if (isPresetOrEmptyTags(profileForm.tags)) {
      profileForm.tags = categoryDefaultTags.value[profileForm.category] || ''
    }
  }
}

const applyCategoryTagsFor = async (scope) => {
  const targetCat = scope === 'settings' ? settings.value.default_category : (scope === 'profile' ? profileForm.category : category.value)
  const nextTags = categoryDefaultTags.value[targetCat] || ''
  const currentVal = scope === 'settings' ? settings.value.default_tags : (scope === 'profile' ? profileForm.tags : tags.value)

  if (currentVal && currentVal.trim() && !isPresetOrEmptyTags(currentVal)) {
    const confirmed = await showConfirm(
      'Tags saat ini sudah berisi kustomisasi Anda. Ganti dengan daftar tag lengkap bawaan kategori ini?',
      { title: 'Konfirmasi Isi Tag Kategori', type: 'warning', confirmText: 'Ya, Gunakan Tag Kategori' }
    )
    if (!confirmed) return
  }
  if (scope === 'settings') settings.value.default_tags = nextTags
  else if (scope === 'profile') profileForm.tags = nextTags
  else tags.value = nextTags
}

const currentSelectedSettingsNiche = computed(() => {
  return youtubeNiches.value.find(n => n.key === settings.value.default_niche) || null
})

const fetchCategories = async () => {
  try {
    const res = await apiFetch('/youtube/categories')
    if (res?.categories?.length) youtubeCategories.value = res.categories
    if (res?.default_tags_by_category) categoryDefaultTags.value = res.default_tags_by_category
    if (Array.isArray(res?.niches)) youtubeNiches.value = res.niches
  } catch (err) {
    console.error('Gagal mengambil daftar kategori/niche:', err)
  }
}

const onNicheChanged = (scope) => {
  const targetKey = scope === 'settings' ? settings.value.default_niche : (scope === 'profile' ? profileForm.niche : selectedNiche.value)
  const found = youtubeNiches.value.find(n => n.key === targetKey)
  if (!found) return
  if (scope === 'settings') {
    settings.value.default_category = found.youtube_category_id || settings.value.default_category
    if (found.tags) settings.value.default_tags = found.tags
  } else if (scope === 'profile') {
    profileForm.category = found.youtube_category_id || profileForm.category
    if (found.tags) profileForm.tags = found.tags
  } else {
    category.value = found.youtube_category_id || category.value
    if (found.tags) tags.value = found.tags
  }
}

const generateUploadTitleNow = async () => {
  const rawName = selectedFile.value?.name || title.value || 'Video Diskusi Terbaru'
  isGeneratingAiTitle.value = true
  try {
    const res = await apiFetch('/youtube/generate-title', {
      method: 'POST',
      body: {
        filename: rawName,
        category_id: category.value,
        niche: selectedNiche.value
      }
    })
    if (res?.title) title.value = res.title
    if (res?.description) description.value = res.description
    if (res?.tags) tags.value = res.tags
    if (res?.category) category.value = res.category
    showSuccess(
      `Judul diracik via ${res?.source === 'gemini' ? 'Gemini AI' : 'Smart Rule Lokal'}${res?.ai_warning ? ' (' + res.ai_warning + ')' : ''}! ✨`,
      'Judul Menarik Siap'
    )
  } catch (err) {
    showError('Gagal meracik judul: ' + (err?.data?.detail || err.message), 'Gagal Generate')
  } finally {
    isGeneratingAiTitle.value = false
  }
}

const testSampleAiTitle = async () => {
  isTestingAiTitle.value = true
  try {
    // Simpan sementara api_key / model / mode bila baru diubah sebelum uji
    await apiFetch('/youtube/settings', {
      method: 'POST',
      body: {
        ai_title_mode: settings.value.ai_title_mode || 'hybrid',
        gemini_api_key: settings.value.gemini_api_key,
        gemini_model: settings.value.gemini_model || 'gemini-2.5-flash-lite',
        default_niche: settings.value.default_niche || 'diskusi_kritis'
      }
    })
    sampleAiPreview.value = await apiFetch('/youtube/generate-title', {
      method: 'POST',
      body: {
        filename: 'Misteri_Jalan_Sepi_Malam_Jumat.mp4',
        category_id: settings.value.default_category,
        niche: settings.value.default_niche,
        ai_mode: settings.value.ai_title_mode
      }
    })
  } catch (err) {
    showError('Gagal menguji AI Title: ' + (err?.data?.detail || err.message), 'Uji Gagal')
  } finally {
    isTestingAiTitle.value = false
  }
}

const saveCustomNicheWithConfirm = async () => {
  if (!customNicheForm.label.trim()) {
    showWarning('Nama tema/kategori wajib diisi.', 'Data Kosong')
    return
  }
  const confirmed = await showConfirm(
    `Simpan tema konten custom "${customNicheForm.label}"? Akan langsung tersedia di Upload Studio, Multi-Scheduler, dan Smart Scheduler.`,
    { title: 'Konfirmasi Tambah Tema/Kategori Custom', type: 'warning', confirmText: 'Ya, Simpan' }
  )
  if (!confirmed) return
  try {
    const res = await apiFetch('/youtube/niches', { method: 'POST', body: { ...customNicheForm } })
    if (Array.isArray(res?.niches)) youtubeNiches.value = res.niches
    if (res?.niche?.key) {
      settings.value.default_niche = res.niche.key
      onNicheChanged('settings')
    }
    customNicheForm.label = ''
    customNicheForm.sample_channels = ''
    customNicheForm.tags = ''
    showCustomNicheForm.value = false
    showSuccess('Tema/kategori custom berhasil ditambahkan! 🎉', 'Tema Tersimpan')
  } catch (err) {
    showError('Gagal menyimpan tema custom: ' + (err?.data?.detail || err.message), 'Gagal Simpan')
  }
}

const deleteCustomNicheWithConfirm = async (key) => {
  const confirmed = await showConfirm(
    'Yakin ingin menghapus tema custom ini? Profil scheduler yang ada tetap aman.',
    { title: 'Hapus Tema Custom', type: 'error', confirmText: 'Ya, Hapus' }
  )
  if (!confirmed) return
  try {
    const res = await apiFetch(`/youtube/niches/${encodeURIComponent(key)}`, { method: 'DELETE' })
    if (Array.isArray(res?.niches)) youtubeNiches.value = res.niches
    settings.value.default_niche = 'diskusi_kritis'
    showSuccess('Tema custom dihapus.', 'Terhapus')
  } catch (err) {
    showError('Gagal menghapus tema: ' + (err?.data?.detail || err.message), 'Gagal Hapus')
  }
}

const resetUploadStudioToDefault = async () => {
  const confirmed = await showConfirm(
    'Reset judul, deskripsi (tanpa link eksternal Clipper), tags, privasi & kategori di Upload Studio ke template default?',
    { title: 'Reset Upload Studio ke Default', type: 'warning', confirmText: 'Ya, Reset' }
  )
  if (!confirmed) return
  const todayStr = new Date().toISOString().slice(0, 10)
  const fileStem = selectedFile.value ? selectedFile.value.name.replace(/\.[^/.]+$/, '').replace(/[_-]+/g, ' ').trim() : `Video ${todayStr}`
  const cat = settings.value.default_category || '28'
  title.value = (settings.value.default_title_format || '{filename}').replaceAll('{filename}', fileStem).replaceAll('{date}', todayStr)
  description.value = (settings.value.default_description || CLEAN_DEFAULT_DESCRIPTION).replaceAll('{filename}', fileStem).replaceAll('{date}', todayStr)
  tags.value = settings.value.default_tags || categoryDefaultTags.value[cat] || ''
  privacy.value = settings.value.default_privacy || 'unlisted'
  category.value = cat
  showSuccess('Form Upload Studio berhasil dikembalikan ke template default.', 'Reset Berhasil')
}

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
  const todayStr = new Date().toISOString().slice(0, 10)
  title.value = (settings.value.default_title_format || '{filename}').replaceAll('{filename}', cleanName).replaceAll('{date}', todayStr)
  if (settings.value.default_description) {
    description.value = settings.value.default_description.replaceAll('{filename}', cleanName).replaceAll('{date}', todayStr)
  }
  if (settings.value.default_tags) {
    tags.value = settings.value.default_tags
  }
}

const clearFile = () => {
  selectedFile.value = null
  previewUrl.value = null
}

const handleUploadThumbnailPicked = (e) => {
  const f = e.target.files?.[0]
  if (!f) return
  selectedThumbnailFile.value = f
  uploadThumbPreview.value = URL.createObjectURL(f)
}

const clearSelectedThumbnail = () => {
  selectedThumbnailFile.value = null
  uploadThumbPreview.value = ''
  if (uploadThumbInputRef.value) uploadThumbInputRef.value.value = ''
}

const handleDefaultThumbPicked = async (e) => {
  const f = e.target.files?.[0]
  if (!f) return
  isUploadingDefaultThumb.value = true
  try {
    const fd = new FormData()
    fd.append('file', f)
    const res = await apiFetch('/youtube/settings/default-thumbnail', { method: 'POST', body: fd })
    settings.value.default_thumbnail_path = res.path || 'uploads/thumbnails/default_thumbnail.jpg'
    defaultThumbPreviewUrl.value = `${apiBase}/youtube/settings/default-thumbnail/preview?t=${Date.now()}`
    showSuccess('Thumbnail default berhasil disimpan di server!', 'Thumbnail Default Disimpan')
  } catch (err) {
    showError('Gagal mengupload thumbnail default: ' + (err?.data?.detail || err.message), 'Gagal Upload')
  } finally {
    isUploadingDefaultThumb.value = false
    if (e.target) e.target.value = ''
  }
}

const triggerRowThumbnailUpload = (videoRow) => {
  targetRowForThumb.value = videoRow
  rowThumbInputRef.value?.click()
}

const handleRowThumbnailPicked = async (e) => {
  const f = e.target.files?.[0]
  const row = targetRowForThumb.value
  if (!f || !row) return
  uploadingRowThumbId.value = row.id
  try {
    const fd = new FormData()
    fd.append('file', f)
    const res = await apiFetch(`/youtube/videos/${row.id}/thumbnail`, { method: 'POST', body: fd })
    row.thumbnail_url = `${res.thumbnail_url || `https://i.ytimg.com/vi/${row.youtube_id}/mqdefault.jpg`}?t=${Date.now()}`
    showSuccess(`Thumbnail video "${row.title}" berhasil diperbarui di YouTube! 🖼️`, 'Thumbnail Terpasang')
  } catch (err) {
    showError('Gagal mengganti thumbnail YouTube: ' + (err?.data?.detail || err.message), 'Gagal Update Thumbnail')
  } finally {
    uploadingRowThumbId.value = null
    targetRowForThumb.value = null
    if (e.target) e.target.value = ''
  }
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
  formData.append('thumbnail_mode', uploadThumbnailMode.value || 'auto_frame')
  if (selectedThumbnailFile.value) {
    formData.append('thumbnail', selectedThumbnailFile.value)
  }

  try {
    uploadProgress.value = 45
    const res = await apiFetch('/youtube/upload-file', {
      method: 'POST',
      body: formData
    })
    uploadProgress.value = 100
    lastUploadedVideo.value = res
    await fetchVideos()
    const thumbNote = res?.thumbnail_set
      ? ' Thumbnail terpasang!'
      : (res?.thumbnail_warning ? ` (Catatan thumbnail: ${res.thumbnail_warning})` : '')
    showSuccess(`Video "${res.title || title.value}" berhasil diunggah ke YouTube Studio!${thumbNote} 🚀`, 'Upload Berhasil')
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
    const res = await apiFetch('/youtube/videos')
    videos.value = res || []
  } catch (err) {
    console.error(err)
  }
}

const addUploadTime = () => {
  const val = (newUploadTime.value || '').trim()
  if (!val) return
  if (uploadTimes.value.includes(val)) return
  if (uploadTimes.value.length >= 10) {
    showWarning('Maksimal 10 jam upload per hari.', 'Batas Tercapai')
    return
  }
  uploadTimes.value = [...uploadTimes.value, val].sort()
}

const toggleUploadTime = (t) => {
  if (uploadTimes.value.includes(t)) {
    uploadTimes.value = uploadTimes.value.filter(x => x !== t)
  } else {
    if (uploadTimes.value.length >= 10) {
      showWarning('Maksimal 10 jam upload per hari.', 'Batas Tercapai')
      return
    }
    uploadTimes.value = [...uploadTimes.value, t].sort()
  }
}

const removeUploadTime = (t) => {
  uploadTimes.value = uploadTimes.value.filter(x => x !== t)
}

const syncIntervalFromInput = () => {
  const raw = Number(intervalValue.value || 1)
  if (intervalUnit.value === 'hours') {
    const clampedHours = Math.max(1, Math.min(24, Math.round(raw)))
    intervalValue.value = clampedHours
    intervalMinutes.value = clampedHours * 60
  } else {
    const clampedMins = Math.max(5, Math.min(1440, Math.round(raw)))
    intervalValue.value = clampedMins
    intervalMinutes.value = clampedMins
  }
}

const setIntervalPreset = (val, unit) => {
  intervalUnit.value = unit
  intervalValue.value = val
  syncIntervalFromInput()
}

const applyCustomDailyLimit = () => {
  const parsed = Math.round(Number(customDailyLimit.value || 1))
  const clamped = Math.max(1, Math.min(10, parsed))
  customDailyLimit.value = clamped
  dailyLimit.value = String(clamped)
}

const selectDailyLimitPreset = (val) => {
  dailyLimit.value = val
  if (val !== 'unlimited') {
    customDailyLimit.value = Number(val)
  }
}

const buildFullSchedulerPayload = () => {
  syncIntervalFromInput()
  if (dailyLimit.value !== 'unlimited') {
    applyCustomDailyLimit()
  }
  const cleanRetention = Math.max(0, Math.min(365, Math.round(Number(autoDeleteDays.value ?? 7) || 0)))
  autoDeleteDays.value = cleanRetention
  return {
    scheduler_enabled: autoSchedulerActive.value ? '1' : '0',
    scheduler_folder: (settings.value.scheduler_folder || '').trim(),
    scheduler_mode: jobMode.value,
    scheduler_active_days: selectedDays.value.join(','),
    scheduler_upload_times: uploadTimes.value.slice(0, 10).join(','),
    scheduler_interval_minutes: String(intervalMinutes.value || 30),
    scheduler_daily_limit: String(dailyLimit.value || '2'),
    scheduler_timezone_offset: String(timezoneOffset.value || '7'),
    scheduler_privacy: schedulerPrivacy.value || 'public',
    scheduler_thumbnail_mode: schedulerThumbnailMode.value || 'auto_frame',
    scheduler_auto_delete_days: String(cleanRetention),
    gdrive_folder_id: (settings.value.gdrive_folder_id || '').trim()
  }
}

const buildScheduleSummaryText = () => {
  const statusLabel = autoSchedulerActive.value ? 'AKTIF' : 'NONAKTIF'
  const folderLabel = (settings.value.scheduler_folder || '').trim() || '-'
  const limitLabel = dailyLimit.value === 'unlimited' ? 'Tanpa Batas' : `${dailyLimit.value}x / Hari`
  const visLabel = schedulerPrivacy.value === 'public' ? 'Public (Publik)' : (schedulerPrivacy.value === 'private' ? 'Private' : 'Unlisted')
  const delLabel = Number(autoDeleteDays.value) > 0 ? `${autoDeleteDays.value} Hari (Log DB permanen)` : 'Nonaktif'
  let modeLabel = 'As Soon as Possible'
  if (jobMode.value === 'specific_days') {
    modeLabel = `Hari (${selectedDays.value.join(', ') || '-'}) & Jam (${uploadTimes.value.join(', ') || '-'}) UTC+${timezoneOffset.value}`
  } else if (jobMode.value === 'periodically') {
    modeLabel = `Berkala setiap ${intervalValue.value} ${intervalUnit.value === 'hours' ? 'Jam' : 'Menit'}`
  }
  return `Yakin ingin menyimpan perubahan pengaturan scheduler berikut?\n• Status: ${statusLabel}\n• Folder: ${folderLabel}\n• Visibilitas: ${visLabel}\n• Mode: ${modeLabel}\n• Batas Upload: ${limitLabel}\n• Auto-Hapus File Lama: ${delLabel}`
}

const confirmAndSaveAllScheduler = async ({ title, successMsg, runScan = false }) => {
  const confirmed = await showConfirm(buildScheduleSummaryText(), {
    title: title || 'Konfirmasi Simpan Scheduler',
    type: 'warning',
    confirmText: 'Ya, Simpan Perubahan',
    cancelText: 'Batal'
  })
  if (!confirmed) return false

  await apiFetch('/youtube/settings', {
    method: 'POST',
    body: buildFullSchedulerPayload()
  })
  await Promise.all([fetchSettings(), fetchSchedulerStatus()])
  if (runScan && settings.value.scheduler_folder) {
    await scanFolder()
  }
  if (successMsg) {
    showSuccess(successMsg, 'Pengaturan Tersimpan')
  }
  return true
}

const fetchSchedulerStatus = async () => {
  try {
    const res = await apiFetch('/youtube/scheduler/status')
    if (res) {
      Object.assign(schedulerStatus, res)
      autoSchedulerActive.value = Boolean(res.enabled)
    }
  } catch (err) {
    console.error(err)
  }
}

const toggleAutoScheduler = async () => {
  try {
    const saved = await confirmAndSaveAllScheduler({
      title: autoSchedulerActive.value ? 'Aktifkan Auto-Scheduler?' : 'Nonaktifkan Auto-Scheduler?',
      successMsg: autoSchedulerActive.value
        ? 'Auto-Scheduler Background DIAKTIFKAN dengan seluruh pengaturan terbaru!'
        : 'Auto-Scheduler Background DINONAKTIFKAN.'
    })
    if (!saved) {
      autoSchedulerActive.value = !autoSchedulerActive.value
    }
  } catch (err) {
    autoSchedulerActive.value = !autoSchedulerActive.value
    showError('Gagal mengubah status scheduler: ' + (err?.data?.detail || err.message), 'Gagal Simpan')
  }
}

const runSchedulerNow = async () => {
  isRunningSchedulerNow.value = true
  try {
    const res = await apiFetch('/youtube/scheduler/run-now', { method: 'POST' })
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
    const res = await apiFetch('/youtube/settings')
    if (res) {
      Object.assign(settings.value, res)
      if (!settings.value.scheduler_folder) {
        settings.value.scheduler_folder = '/media/youtube'
      }
      autoSchedulerActive.value = res.scheduler_enabled === '1'
      jobMode.value = res.scheduler_mode === 'time' ? 'specific_days' : (res.scheduler_mode || 'asap')
      dailyLimit.value = res.scheduler_daily_limit || '2'
      if (dailyLimit.value !== 'unlimited') {
        const parsedLim = Math.max(1, Math.min(10, Number(dailyLimit.value) || 2))
        dailyLimit.value = String(parsedLim)
        customDailyLimit.value = parsedLim
      }
      const mins = Number(res.scheduler_interval_minutes || 30)
      intervalMinutes.value = mins
      if (mins >= 60 && mins % 60 === 0) {
        intervalUnit.value = 'hours'
        intervalValue.value = mins / 60
      } else {
        intervalUnit.value = 'minutes'
        intervalValue.value = mins
      }
      timezoneOffset.value = res.scheduler_timezone_offset || '7'
      schedulerPrivacy.value = res.scheduler_privacy || res.default_privacy || 'public'
      schedulerThumbnailMode.value = res.scheduler_thumbnail_mode || res.default_thumbnail_mode || 'auto_frame'
      uploadThumbnailMode.value = res.default_thumbnail_mode || 'auto_frame'
      if (res.default_thumbnail_path) {
        defaultThumbPreviewUrl.value = `${apiBase}/youtube/settings/default-thumbnail/preview`
      }
      autoDeleteDays.value = res.scheduler_auto_delete_days !== undefined ? Number(res.scheduler_auto_delete_days) : 7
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
      if (res.default_niche) selectedNiche.value = res.default_niche
      if (!selectedFile.value) {
        if (res.default_description) description.value = res.default_description
        if (res.default_tags) tags.value = res.default_tags
        if (res.default_privacy) privacy.value = res.default_privacy
        if (res.default_category) category.value = res.default_category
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
    await apiFetch('/youtube/settings', {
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

const resetTemplateToDefaults = async () => {
  const targetCat = settings.value.default_category || '28'
  const catLabel = youtubeCategories.value.find(c => c.id === targetCat)?.label || targetCat
  const confirmed = await showConfirm(
    `Yakin ingin mereset Format Judul, Template Deskripsi (bersih tanpa link Clipper eksternal), dan Tags Lengkap ke default kategori "${catLabel}"?`,
    { title: 'Konfirmasi Reset ke Default', type: 'warning', confirmText: 'Ya, Reset ke Default' }
  )
  if (!confirmed) return

  isResettingTemplate.value = true
  try {
    const res = await apiFetch(`/youtube/settings/reset-template?category=${encodeURIComponent(targetCat)}`, {
      method: 'POST'
    })
    if (res?.settings) {
      Object.assign(settings.value, res.settings)
    } else {
      settings.value.default_title_format = '{filename}'
      settings.value.default_description = CLEAN_DEFAULT_DESCRIPTION
      settings.value.default_tags = categoryDefaultTags.value[targetCat] || ''
    }
    description.value = settings.value.default_description
    tags.value = settings.value.default_tags
    category.value = settings.value.default_category || targetCat
    showSuccess(res?.message || 'Template default berhasil direset sesuai kategori!', 'Reset Berhasil')
  } catch (err) {
    showError('Gagal mereset template default: ' + (err?.data?.detail || err.message), 'Reset Gagal')
  } finally {
    isResettingTemplate.value = false
  }
}

const saveTemplateSettings = async () => {
  const hasTitle = Boolean(settings.value.default_title_format && settings.value.default_title_format.trim())
  const hasDesc = Boolean(settings.value.default_description && settings.value.default_description.trim())

  if (!hasTitle && !hasDesc) {
    showWarning('Silakan isi format judul atau deskripsi template sebelum menyimpan.', 'Data Template Kosong')
    return
  }

  const confirmed = await showConfirm(
    `Yakin ingin menyimpan kustomisasi Template Video berikut?\n• Format Judul: ${settings.value.default_title_format}\n• Visibilitas: ${settings.value.default_privacy}\n• Kategori: ${youtubeCategories.value.find(c => c.id === settings.value.default_category)?.label || settings.value.default_category}`,
    { title: 'Konfirmasi Simpan Template', type: 'warning', confirmText: 'Ya, Simpan Template' }
  )
  if (!confirmed) return

  isSavingTemplate.value = true
  try {
    await apiFetch('/youtube/settings', {
      method: 'POST',
      body: {
        default_title_format: settings.value.default_title_format,
        default_description: settings.value.default_description,
        default_tags: settings.value.default_tags,
        default_privacy: settings.value.default_privacy || 'unlisted',
        default_category: settings.value.default_category || '28',
        default_niche: settings.value.default_niche || 'diskusi_kritis',
        ai_title_mode: settings.value.ai_title_mode || 'hybrid',
        gemini_api_key: settings.value.gemini_api_key,
        gemini_model: settings.value.gemini_model || 'gemini-2.5-flash-lite',
        default_thumbnail_mode: settings.value.default_thumbnail_mode || 'auto_frame'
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
    await confirmAndSaveAllScheduler({
      title: 'Konfirmasi Ubah Pengaturan Scheduler',
      successMsg: 'Seluruh pengaturan jadwal & scheduler berhasil diperbarui di server! 📅'
    })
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
    await apiFetch('/youtube/settings', {
      method: 'POST',
      body: {
        client_id: settings.value.client_id.trim(),
        client_secret: settings.value.client_secret.trim(),
        refresh_token: settings.value.refresh_token.trim(),
        auto_refresh_enabled: settings.value.auto_refresh_enabled || '1'
      }
    })
    await apiFetch('/youtube/refresh-token', {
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

const openFolderBrowser = async (targetPath = '', targetMode = '') => {
  if (targetMode) folderModal.target = targetMode
  else if (!folderModal.show) folderModal.target = 'global'
  folderModal.show = true
  folderModal.loading = true
  try {
    const query = targetPath ? `?path=${encodeURIComponent(targetPath)}` : ''
    const res = await apiFetch(`/youtube/browse${query}`)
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
  if (folderModal.target === 'profile') {
    profileForm.folder = folderModal.current_path
    folderModal.show = false
    return
  }
  settings.value.scheduler_folder = folderModal.current_path
  folderModal.show = false
  await saveSchedulerSettings()
}

const cleanupGlobalFilesNow = async () => {
  const days = Math.max(1, Number(autoDeleteDays.value) || 7)
  const confirmed = await showConfirm(
    `Hapus permanen file video dari disk (${settings.value.scheduler_folder}) yang sudah sukses diupload >= ${days} hari?\n\nCatatan: Log di database YouTube tetap tersimpan agar nama file yang sama tidak terupload 2x.`,
    { title: 'Konfirmasi Sapu File Lama', type: 'warning', confirmText: 'Ya, Sapu Sekarang' }
  )
  if (!confirmed) return
  isCleaningUpGlobal.value = true
  try {
    const res = await apiFetch(`/youtube/scheduler/cleanup?retention_days=${days}`, { method: 'POST' })
    await Promise.all([fetchSchedulerStatus(), scanFolder()])
    showSuccess(`Cleanup selesai: ${res.deleted_count || 0} file lama/duplikat dihapus dari disk (log DB tetap aman).`, 'Pembersihan Selesai')
  } catch (err) {
    showError('Gagal menyapu file lama: ' + (err?.data?.detail || err.message), 'Cleanup Gagal')
  } finally {
    isCleaningUpGlobal.value = false
  }
}

const fetchProfiles = async () => {
  try {
    const res = await apiFetch('/youtube/schedulers')
    ytProfiles.value = Array.isArray(res) ? res : []
  } catch (err) {
    console.error('Gagal memuat profil multi-scheduler:', err)
  }
}

const openProfileModal = (profile = null) => {
  if (profile) {
    editingProfileId.value = profile.id
    profileForm.title = profile.title || ''
    profileForm.folder = profile.folder || ''
    profileForm.enabled = Boolean(profile.enabled)
    profileForm.mode = profile.mode || 'specific_days'
    profileForm.active_days = Array.isArray(profile.active_days) && profile.active_days.length ? [...profile.active_days] : ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
    profileForm.upload_times = Array.isArray(profile.upload_times) ? [...profile.upload_times] : ['09:00', '17:00']
    profileForm.daily_limit = String(profile.daily_limit || '2')
    profileForm.timezone_offset = String(profile.timezone_offset || '7')
    profileForm.auto_delete_days = profile.auto_delete_days ?? 7
    profileForm.title_format = profile.title_format || settings.value.default_title_format || '{filename}'
    profileForm.description = profile.description || ''
    profileForm.tags = profile.tags || ''
    profileForm.privacy = profile.privacy || 'unlisted'
    profileForm.category = profile.category || '28'
    profileForm.niche = profile.niche || settings.value.default_niche || 'diskusi_kritis'
    profileForm.ai_title_mode = profile.ai_title_mode || 'hybrid'
    profileForm.thumbnail_mode = profile.thumbnail_mode || 'auto_frame'
    profileForm.refresh_token = profile.has_custom_token ? '__KEEP__' : ''
    const iv = Number(profile.interval_minutes || 30)
    if (iv >= 60 && iv % 60 === 0) {
      profileIntervalUnit.value = 'hours'
      profileIntervalVal.value = iv / 60
    } else {
      profileIntervalUnit.value = 'minutes'
      profileIntervalVal.value = iv
    }
  } else {
    editingProfileId.value = null
    profileForm.title = ''
    profileForm.folder = settings.value.scheduler_folder || '/media/youtube'
    profileForm.enabled = true
    profileForm.mode = 'specific_days'
    profileForm.active_days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
    profileForm.upload_times = ['09:00', '17:00']
    profileForm.daily_limit = '2'
    profileForm.timezone_offset = '7'
    profileForm.auto_delete_days = 7
    profileForm.title_format = settings.value.default_title_format || '{filename}'
    profileForm.description = settings.value.default_description || ''
    profileForm.category = settings.value.default_category || '28'
    profileForm.niche = settings.value.default_niche || 'diskusi_kritis'
    profileForm.ai_title_mode = settings.value.ai_title_mode || 'hybrid'
    profileForm.tags = settings.value.default_tags || categoryDefaultTags.value[profileForm.category] || ''
    profileForm.privacy = schedulerPrivacy.value || settings.value.default_privacy || 'public'
    profileForm.thumbnail_mode = schedulerThumbnailMode.value || settings.value.default_thumbnail_mode || 'auto_frame'
    profileForm.refresh_token = ''
    profileIntervalUnit.value = 'minutes'
    profileIntervalVal.value = 30
  }
  profileModalOpen.value = true
}

const toggleProfileDay = (key) => {
  if (profileForm.active_days.includes(key)) {
    profileForm.active_days = profileForm.active_days.filter(d => d !== key)
  } else {
    profileForm.active_days.push(key)
  }
}

const addProfileTime = () => {
  const val = (profileNewTime.value || '').trim()
  if (!val || profileForm.upload_times.length >= 10) return
  if (!profileForm.upload_times.includes(val)) {
    profileForm.upload_times = [...profileForm.upload_times, val].sort()
  }
}

const saveProfileWithConfirm = async () => {
  const ivMins = profileIntervalUnit.value === 'hours'
    ? Math.max(1, Math.min(24, Number(profileIntervalVal.value) || 1)) * 60
    : Math.max(1, Math.min(1440, Number(profileIntervalVal.value) || 30))

  const confirmed = await showConfirm(
    `Yakin ingin ${editingProfileId.value ? 'memperbarui' : 'membuat'} profil "${profileForm.title}"?\n• Folder: ${profileForm.folder}\n• Kuota: ${profileForm.daily_limit === 'unlimited' ? 'Tanpa Batas' : profileForm.daily_limit + 'x/hari'}\n• Auto-Hapus File: ${profileForm.auto_delete_days > 0 ? profileForm.auto_delete_days + ' hari (Log DB permanen)' : 'Nonaktif'}`,
    { title: 'Konfirmasi Simpan Profil Scheduler', type: 'warning', confirmText: 'Ya, Simpan Profil' }
  )
  if (!confirmed) return

  isSavingProfile.value = true
  try {
    const body = {
      title: profileForm.title.trim(),
      folder: profileForm.folder.trim(),
      enabled: profileForm.enabled,
      mode: profileForm.mode,
      active_days: profileForm.active_days,
      upload_times: profileForm.upload_times.slice(0, 10),
      interval_minutes: ivMins,
      daily_limit: profileForm.daily_limit,
      timezone_offset: profileForm.timezone_offset,
      auto_delete_days: Math.max(0, Math.min(365, Number(profileForm.auto_delete_days) || 0)),
      title_format: profileForm.title_format,
      description: profileForm.description,
      tags: profileForm.tags,
      privacy: profileForm.privacy,
      category: profileForm.category,
      niche: profileForm.niche || 'diskusi_kritis',
      ai_title_mode: profileForm.ai_title_mode || 'hybrid',
      thumbnail_mode: profileForm.thumbnail_mode || 'auto_frame',
      refresh_token: (profileForm.refresh_token || '').trim() || '__CLEAR__'
    }
    if (editingProfileId.value) {
      await apiFetch(`/youtube/schedulers/${editingProfileId.value}`, { method: 'PUT', body })
    } else {
      await apiFetch('/youtube/schedulers', { method: 'POST', body })
    }
    profileModalOpen.value = false
    await fetchProfiles()
    showSuccess(`Profil "${profileForm.title}" berhasil disimpan & tersinkron ke Smart Scheduler! 🚀`, 'Profil Tersimpan')
  } catch (err) {
    showError('Gagal menyimpan profil: ' + (err?.data?.detail || err.message), 'Gagal Simpan')
  } finally {
    isSavingProfile.value = false
  }
}

const toggleProfileEnabled = async (p) => {
  const targetState = !p.enabled
  const confirmed = await showConfirm(
    `Yakin ingin ${targetState ? 'mengaktifkan' : 'menonaktifkan'} profil "${p.title}"?`,
    { title: 'Konfirmasi Ubah Status Profil', type: 'warning', confirmText: 'Ya, Ubah' }
  )
  if (!confirmed) {
    await fetchProfiles()
    return
  }
  try {
    await apiFetch(`/youtube/schedulers/${p.id}`, {
      method: 'PUT',
      body: { title: p.title, enabled: targetState }
    })
    await fetchProfiles()
  } catch (err) {
    await fetchProfiles()
    showError('Gagal mengubah status profil: ' + (err?.data?.detail || err.message), 'Gagal')
  }
}

const runProfileNow = async (p) => {
  runningProfileId.value = p.id
  try {
    const res = await apiFetch(`/youtube/schedulers/${p.id}/run-now`, { method: 'POST' })
    await Promise.all([fetchProfiles(), fetchVideos()])
    if (res?.uploaded) {
      showSuccess(`[${p.title}] Berhasil mengupload "${res.file || res.title}" ke YouTube! 🚀`, 'Upload Sukses')
    } else {
      showWarning(res?.message || `Profil "${p.title}" selesai dicek.`, 'Info Profil')
    }
  } catch (err) {
    await fetchProfiles()
    showError('Gagal menjalankan profil: ' + (err?.data?.detail || err.message), 'Gagal')
  } finally {
    runningProfileId.value = null
  }
}

const cleanupProfileNow = async (p) => {
  const confirmed = await showConfirm(
    `Sapu file di "${p.folder}" yang sudah sukses diupload >= ${p.auto_delete_days} hari?\nLog database tetap tersimpan permanen.`,
    { title: `Cleanup "${p.title}"`, type: 'warning', confirmText: 'Ya, Sapu' }
  )
  if (!confirmed) return
  cleaningProfileId.value = p.id
  try {
    const res = await apiFetch(`/youtube/schedulers/${p.id}/cleanup`, { method: 'POST' })
    await fetchProfiles()
    showSuccess(`Cleanup "${p.title}" selesai: ${res.deleted_count || 0} file dihapus.`, 'Cleanup Sukses')
  } catch (err) {
    showError('Gagal cleanup profil: ' + (err?.data?.detail || err.message), 'Gagal')
  } finally {
    cleaningProfileId.value = null
  }
}

const deleteProfile = async (p) => {
  const confirmed = await showConfirm(
    `Hapus profil "${p.title}"? Riwayat upload di database tetap disimpan aman.`,
    { title: 'Hapus Profil Scheduler', type: 'error', confirmText: 'Ya, Hapus' }
  )
  if (!confirmed) return
  try {
    await apiFetch(`/youtube/schedulers/${p.id}`, { method: 'DELETE' })
    await fetchProfiles()
    showSuccess(`Profil "${p.title}" dihapus.`, 'Profil Dihapus')
  } catch (err) {
    showError('Gagal menghapus profil: ' + (err?.data?.detail || err.message), 'Gagal Hapus')
  }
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
    const res = await apiFetch('/youtube/upload-local', {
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

    const res = await apiFetch('/youtube/upload-file', {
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
    const res = await apiFetch(`/youtube/scan?folder=${encodeURIComponent(settings.value.scheduler_folder.trim())}`)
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
    settings.value.scheduler_folder = settings.value.scheduler_folder.trim()
    await confirmAndSaveAllScheduler({
      title: 'Konfirmasi Simpan Path & Scheduler',
      successMsg: 'Path folder & seluruh pengaturan scheduler berhasil disimpan!',
      runScan: true
    })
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
  fetchCategories()
  fetchVideos()
  fetchSettings()
  fetchSchedulerStatus()
  fetchProfiles()
})
</script>
