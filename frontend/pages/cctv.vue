<template>
  <div>
    <!-- Page Header Bar -->
    <div class="page-header-bar">
      <div class="page-header-left">
        <h1 class="page-title">Home CCTV Surveillance & Monitor</h1>
      </div>
      <div class="page-header-right">
        <ul class="breadcrumb-style">
          <li class="bc-item"><a href="/" class="bc-link">Project YOU</a></li>
          <li class="bc-item bc-current">CCTV Monitor</li>
        </ul>
      </div>
    </div>

    <!-- Alert Status -->
    <div v-if="alertMessage" :class="alertSuccess ? 'bg-label-success' : 'bg-label-danger'" style="padding: 12px 16px; border-radius: 8px; margin-bottom: 20px;">
      <i :class="alertSuccess ? 'ti ti-check' : 'ti ti-alert-triangle'"></i> {{ alertMessage }}
    </div>

    <!-- Tab Navigasi CCTV (Defensive Guards Style Standard) -->
    <div class="nav-tabs" style="margin-bottom: 24px; display: flex; gap: 8px;">
      <button 
        class="nav-link" 
        :class="{ 'active': activeTab === 'local' }" 
        @click="switchTab('local')"
        style="font-size: 13.5px; font-weight: 600;"
      >
        <i class="ti ti-camera"></i> Kamera Studio & Rumah
        <span class="badge bg-label-secondary" style="font-size: 11px; margin-left: 6px;">{{ camerasList.length }} Cam</span>
      </button>

      <button 
        class="nav-link" 
        :class="{ 'active': activeTab === 'external' }" 
        @click="switchTab('external')"
        style="font-size: 13.5px; font-weight: 600;"
      >
        <i class="ti ti-world"></i> CCTV Pantau Himatech (Web)
        <span class="badge bg-label-success" style="font-size: 11px; margin-left: 6px;">Online</span>
      </button>
    </div>

    <!-- Quick Switcher Banner jika sedang di Tab Kamera Lokal -->
    <div v-if="activeTab === 'local'" class="card" style="margin-bottom: 20px; border-left: 4px solid var(--primary); background: rgba(99,102,241,0.03);">
      <div class="card-body" style="padding: 12px 18px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
        <div style="display: flex; align-items: center; gap: 10px;">
          <i class="ti ti-world" style="font-size: 20px; color: var(--primary);"></i>
          <div>
            <strong style="font-size: 13px;">CCTV Eksternal: Pantau Himatech</strong>
            <small style="display: block; color: var(--text-gray);">Tersedia pemantau web langsung dari <code>pantau.himatech.my.id</code></small>
          </div>
        </div>
        <button class="btn btn-primary" style="font-size: 12px; padding: 5px 12px;" @click="switchTab('external')">
          <i class="ti ti-eye"></i> Buka CCTV Himatech
        </button>
      </div>
    </div>

    <!-- ============================================================ -->
    <!-- TAB 1: KAMERA LOKAL (Existing) -->
    <!-- ============================================================ -->
    <template v-if="activeTab === 'local'">
      <!-- Toolbar Kontrol CCTV & Layout Switcher -->
      <div class="card" style="margin-bottom: 20px;">
        <div class="card-body" style="padding: 14px 20px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
          <div style="display: flex; align-items: center; gap: 12px;">
            <span style="font-weight: 700; font-size: 13.5px;">Mode Grid Layar:</span>
            <button 
              class="btn" 
              :class="gridCols === 2 ? 'btn-primary' : 'btn-secondary'" 
              style="padding: 6px 12px; font-size: 12px;"
              @click="gridCols = 2"
            >
              <i class="ti ti-layout-grid"></i> 2x2 Grid (Multi-Cam)
            </button>
            <button 
              class="btn" 
              :class="gridCols === 1 ? 'btn-primary' : 'btn-secondary'" 
              style="padding: 6px 12px; font-size: 12px;"
              @click="gridCols = 1"
            >
              <i class="ti ti-square"></i> 1x1 Focus
            </button>
          </div>

          <div style="display: flex; gap: 10px;">
            <button class="btn btn-outline-primary" style="font-size: 12px;" @click="showAddModal = !showAddModal">
              <i class="ti ti-plus"></i> Tambah Kamera
            </button>
            <button 
              class="btn btn-secondary" 
              style="font-size: 12px; display: inline-flex; align-items: center; gap: 6px;" 
              :disabled="isRefreshing"
              @click="refreshStreams"
            >
              <i class="ti ti-loader-2 spin-anim" v-if="isRefreshing"></i>
              <i class="ti ti-refresh" v-else></i>
              <span>{{ isRefreshing ? 'Menyegarkan...' : 'Refresh Stream' }}</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Modal Form Tambah Kamera -->
      <div v-if="showAddModal" class="card" style="margin-bottom: 20px; border: 2px solid var(--primary);">
        <div class="card-header">
          <span>+ Daftarkan Kamera CCTV Baru</span>
          <button class="icon-btn" style="width: 28px; height: 28px;" @click="showAddModal = false">
            <i class="ti ti-x"></i>
          </button>
        </div>
        <div class="card-body">
          <form @submit.prevent="handleAddCamera" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; align-items: end;">
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label">Nama Kamera</label>
              <input type="text" v-model="newCam.name" class="form-control" placeholder="Contoh: Kamera Balkon Atas" required />
            </div>
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label">Lokasi Pasang</label>
              <input type="text" v-model="newCam.location" class="form-control" placeholder="Contoh: Balkon Lantai 2" required />
            </div>
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label">URL RTSP / Stream</label>
              <input type="text" v-model="newCam.stream_url" class="form-control" placeholder="rtsp://192.168.1.25:554/live" />
            </div>
            <button type="submit" class="btn btn-primary" :disabled="isAddingCam">
              <i class="ti ti-check"></i> Simpan Kamera
            </button>
          </form>
        </div>
      </div>

      <!-- Multi-Camera Grid Display -->
      <div :style="`display: grid; grid-template-columns: repeat(${gridCols}, 1fr); gap: 16px; margin-bottom: 24px;`">
        <div v-for="cam in camerasList" :key="cam.id" class="card" style="margin-bottom: 0; overflow: hidden;">
          <!-- Header Info Kamera -->
          <div class="card-header" style="padding: 10px 16px; background: rgba(0,0,0,0.02);">
            <div style="display: flex; align-items: center; gap: 8px;">
              <span class="minimal-status-dot dot-active"></span>
              <strong>{{ cam.name }}</strong>
              <small style="color: var(--text-gray);">({{ cam.location }})</small>
            </div>
            <div style="display: flex; gap: 6px;">
              <span v-if="cam.is_recording" class="badge bg-label-danger" style="font-size: 10px;">REC ●</span>
              <span class="badge bg-label-success" style="font-size: 10px;">{{ cam.resolution }}</span>
            </div>
          </div>

          <!-- Live MJPEG Stream Video Area -->
          <div class="cctv-feed-card" style="border-radius: 0; border: none; aspect-ratio: 16/9;">
            <img 
              :src="`${backendBase}/api/cctv/${cam.id}/stream?t=${streamTimestamp}`" 
              alt="Live Stream Feed" 
              style="width: 100%; height: 100%; object-fit: cover;" 
            />

            <!-- Action Overlay Buttons di bawah video -->
            <div class="cctv-feed-footer">
              <button 
                class="btn btn-secondary" 
                style="padding: 4px 8px; font-size: 11px; background: rgba(0,0,0,0.7); color: #fff; border: 1px solid rgba(255,255,255,0.2);"
                @click="takeSnapshot(cam.id)"
                title="Ambil Foto Snapshot"
              >
                <i class="ti ti-camera"></i> Snapshot
              </button>

              <button 
                class="btn btn-secondary" 
                style="padding: 4px 8px; font-size: 11px; background: rgba(0,0,0,0.7); color: #fff; border: 1px solid rgba(255,255,255,0.2);"
                @click="toggleRecord(cam.id)"
                title="Toggle Status Rekam"
              >
                <i class="ti ti-disc"></i> {{ cam.is_recording ? 'Stop REC' : 'Start REC' }}
              </button>

              <button 
                class="btn btn-secondary" 
                style="padding: 4px 8px; font-size: 11px; background: rgba(220,53,69,0.8); color: #fff; border: none;"
                @click="triggerAlarm(cam.id)"
                title="Uji Sensor Deteksi Gerak"
              >
                <i class="ti ti-bell-ringing"></i> Tes Alarm Gerak
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Riwayat Alarm & Kejadian Gerakan CCTV -->
      <div class="card">
        <div class="card-header">
          <div style="display: flex; align-items: center; gap: 8px;">
            <i class="ti ti-history" style="color: var(--primary);"></i>
            <span>Log Kejadian & Alarm Deteksi Gerakan (Events)</span>
          </div>
          <button class="btn btn-secondary" style="font-size: 12px; padding: 4px 10px;" @click="loadEvents">
            <i class="ti ti-refresh"></i> Perbarui Log
          </button>
        </div>
        <div class="card-body" style="padding: 0;">
          <div class="custom-dt-container" style="border: none; padding: 0;">
            <table>
              <thead>
                <tr>
                  <th>Waktu</th>
                  <th>Kamera</th>
                  <th>Lokasi</th>
                  <th>Tipe Kejadian</th>
                  <th>Keterangan</th>
                  <th>Bukti Snapshot</th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="eventsList.length === 0">
                  <td colspan="6" style="text-align: center; padding: 24px; color: var(--text-gray);">
                    Belum ada catatan alarm gerakan.
                  </td>
                </tr>
                <tr v-for="e in eventsList" :key="e.id">
                  <td style="font-size: 12.5px;">{{ e.timestamp }}</td>
                  <td><strong>{{ e.camera_name }}</strong></td>
                  <td>{{ e.location }}</td>
                  <td>
                    <span class="badge bg-label-danger">
                      <i class="ti ti-alert-triangle"></i> {{ e.event_type }}
                    </span>
                  </td>
                  <td>{{ e.description }}</td>
                  <td>
                    <a 
                      v-if="e.snapshot_url" 
                      :href="`${backendBase}${e.snapshot_url}`" 
                      target="_blank" 
                      class="btn btn-outline-primary" 
                      style="font-size: 11px; padding: 3px 8px;"
                    >
                      <i class="ti ti-photo"></i> Lihat Foto
                    </a>
                    <span v-else style="color: var(--text-gray); font-size: 11px;">Tidak ada foto</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </template>

    <!-- ============================================================ -->
    <!-- TAB 2: CCTV EKSTERNAL (Web-Based Monitoring) -->
    <!-- ============================================================ -->
    <template v-if="activeTab === 'external'">
      <!-- Toolbar Eksternal -->
      <div class="card" style="margin-bottom: 20px;">
        <div class="card-body" style="padding: 14px 20px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
          <div style="display: flex; align-items: center; gap: 8px;">
            <i class="ti ti-world" style="color: var(--primary); font-size: 18px;"></i>
            <span style="font-weight: 700; font-size: 14px;">Daftar CCTV Eksternal (Web-Based)</span>
          </div>
          <div style="display: flex; gap: 10px;">
            <button class="btn btn-outline-primary" style="font-size: 12px;" @click="showExtAddForm = !showExtAddForm">
              <i class="ti ti-plus"></i> Tambah CCTV Eksternal
            </button>
            <button class="btn btn-secondary" style="font-size: 12px;" @click="loadExternalCCTV">
              <i class="ti ti-refresh"></i> Refresh
            </button>
          </div>
        </div>
      </div>

      <!-- Form Tambah CCTV Eksternal -->
      <div v-if="showExtAddForm" class="card" style="margin-bottom: 20px; border: 2px solid var(--primary);">
        <div class="card-header">
          <span><i class="ti ti-world-plus" style="margin-right: 6px;"></i> Daftarkan CCTV Eksternal Baru</span>
          <button class="icon-btn" style="width: 28px; height: 28px;" @click="showExtAddForm = false">
            <i class="ti ti-x"></i>
          </button>
        </div>
        <div class="card-body">
          <form @submit.prevent="handleAddExternal" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; align-items: end;">
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label">Nama / Label</label>
              <input type="text" v-model="newExt.name" class="form-control" placeholder="Contoh: Pantau Himatech" required />
            </div>
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label">URL Website CCTV</label>
              <input type="url" v-model="newExt.site_url" class="form-control" placeholder="https://pantau.himatech.my.id" required />
            </div>
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label">Username Login</label>
              <input type="text" v-model="newExt.username" class="form-control" placeholder="Username akun CCTV" />
            </div>
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label">Password Login</label>
              <input type="text" v-model="newExt.password" class="form-control" placeholder="Password akun CCTV" />
            </div>
            <div class="form-group" style="margin-bottom: 0; grid-column: 1 / -1;">
              <label class="form-label">Catatan (Opsional)</label>
              <input type="text" v-model="newExt.notes" class="form-control" placeholder="Catatan tambahan..." />
            </div>
            <button type="submit" class="btn btn-primary" :disabled="isSavingExt">
              <i class="ti ti-check"></i> {{ isSavingExt ? 'Menyimpan...' : 'Simpan' }}
            </button>
          </form>
        </div>
      </div>

      <!-- Daftar CCTV Eksternal Cards -->
      <div v-if="externalList.length === 0 && !showExtAddForm" class="card" style="margin-bottom: 20px;">
        <div class="card-body" style="text-align: center; padding: 40px;">
          <i class="ti ti-world-off" style="font-size: 42px; color: var(--text-gray); display: block; margin-bottom: 12px;"></i>
          <p style="color: var(--text-gray); margin-bottom: 14px;">Belum ada CCTV Eksternal yang didaftarkan.</p>
          <button class="btn btn-primary" @click="showExtAddForm = true">
            <i class="ti ti-plus"></i> Tambah Sekarang
          </button>
        </div>
      </div>

      <div v-for="ext in externalList" :key="ext.id" class="card" style="margin-bottom: 20px; overflow: hidden;">
        <!-- Header -->
        <div class="card-header" style="padding: 12px 20px;">
          <div style="display: flex; align-items: center; gap: 10px;">
            <span class="minimal-status-dot" :class="ext.is_active ? 'dot-active' : 'dot-offline'"></span>
            <strong style="font-size: 14px;">{{ ext.name }}</strong>
            <span class="badge bg-label-primary" style="font-size: 10px;">Eksternal</span>
          </div>
          <div style="display: flex; gap: 8px; align-items: center;">
            <!-- Toggle Credential Panel -->
            <button 
              class="btn btn-secondary" 
              style="font-size: 11px; padding: 4px 10px;"
              @click="toggleCredentialPanel(ext.id)"
            >
              <i class="ti ti-key"></i> Kredensial
            </button>
            <!-- Edit -->
            <button 
              class="btn btn-outline-primary" 
              style="font-size: 11px; padding: 4px 10px;"
              @click="startEditExternal(ext)"
            >
              <i class="ti ti-pencil"></i> Edit
            </button>
            <!-- Buka di Tab Baru -->
            <a 
              :href="ext.site_url" 
              target="_blank" 
              class="btn btn-secondary" 
              style="font-size: 11px; padding: 4px 10px; text-decoration: none;"
            >
              <i class="ti ti-external-link"></i> Buka Tab Baru
            </a>
            <!-- Hapus -->
            <button 
              class="btn btn-secondary" 
              style="font-size: 11px; padding: 4px 10px; color: #dc3545;"
              @click="handleDeleteExternal(ext.id, ext.name)"
            >
              <i class="ti ti-trash"></i>
            </button>
          </div>
        </div>

        <!-- Credential Panel (Toggle) -->
        <div v-if="visibleCredPanel === ext.id" style="padding: 12px 20px; background: rgba(99,102,241,0.04); border-top: 1px solid var(--border); border-bottom: 1px solid var(--border);">
          <div style="display: flex; gap: 20px; flex-wrap: wrap; align-items: center;">
            <div>
              <small style="color: var(--text-gray); font-size: 11px;">Username:</small>
              <div style="display: flex; align-items: center; gap: 6px;">
                <code style="font-size: 13px; background: var(--bg-secondary); padding: 4px 10px; border-radius: 6px;">{{ ext.username || '(belum diisi)' }}</code>
                <button v-if="ext.username" class="icon-btn" style="width: 24px; height: 24px;" @click="copyToClip(ext.username)" title="Salin">
                  <i class="ti ti-copy" style="font-size: 13px;"></i>
                </button>
              </div>
            </div>
            <div>
              <small style="color: var(--text-gray); font-size: 11px;">Password:</small>
              <div style="display: flex; align-items: center; gap: 6px;">
                <code style="font-size: 13px; background: var(--bg-secondary); padding: 4px 10px; border-radius: 6px;">
                  {{ showPassId === ext.id ? (ext.password || '(belum diisi)') : '••••••••' }}
                </code>
                <button class="icon-btn" style="width: 24px; height: 24px;" @click="showPassId = showPassId === ext.id ? null : ext.id" title="Tampilkan / Sembunyikan">
                  <i :class="showPassId === ext.id ? 'ti ti-eye-off' : 'ti ti-eye'" style="font-size: 13px;"></i>
                </button>
                <button v-if="ext.password" class="icon-btn" style="width: 24px; height: 24px;" @click="copyToClip(ext.password)" title="Salin">
                  <i class="ti ti-copy" style="font-size: 13px;"></i>
                </button>
              </div>
            </div>
            <div v-if="ext.notes">
              <small style="color: var(--text-gray); font-size: 11px;">Catatan:</small>
              <div style="font-size: 12.5px;">{{ ext.notes }}</div>
            </div>
          </div>
        </div>

        <!-- Edit Form (Inline) -->
        <div v-if="editExtId === ext.id" style="padding: 16px 20px; background: rgba(99,102,241,0.06); border-top: 1px solid var(--border);">
          <form @submit.prevent="handleUpdateExternal" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; align-items: end;">
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label" style="font-size: 12px;">Nama</label>
              <input type="text" v-model="editExt.name" class="form-control" required />
            </div>
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label" style="font-size: 12px;">URL Website</label>
              <input type="url" v-model="editExt.site_url" class="form-control" required />
            </div>
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label" style="font-size: 12px;">Username</label>
              <input type="text" v-model="editExt.username" class="form-control" />
            </div>
            <div class="form-group" style="margin-bottom: 0;">
              <label class="form-label" style="font-size: 12px;">Password</label>
              <input type="text" v-model="editExt.password" class="form-control" />
            </div>
            <div class="form-group" style="margin-bottom: 0; grid-column: 1 / -1;">
              <label class="form-label" style="font-size: 12px;">Catatan</label>
              <input type="text" v-model="editExt.notes" class="form-control" />
            </div>
            <div style="display: flex; gap: 8px;">
              <button type="submit" class="btn btn-primary" style="font-size: 12px;" :disabled="isSavingExt">
                <i class="ti ti-check"></i> Simpan Perubahan
              </button>
              <button type="button" class="btn btn-secondary" style="font-size: 12px;" @click="editExtId = null">
                Batal
              </button>
            </div>
          </form>
        </div>

        <!-- Area Tampilan CCTV Eksternal -->
        <div v-if="ext.is_active" style="padding: 24px; background: linear-gradient(135deg, rgba(15,23,20,0.95), rgba(20,35,30,0.95)); border-radius: 0 0 12px 12px; color: #fff;">
          
          <!-- Notice Info Proteksi Cloudflare / X-Frame-Options -->
          <div style="background: rgba(234,179,8,0.12); border: 1px solid rgba(234,179,8,0.3); border-radius: 8px; padding: 12px 16px; margin-bottom: 20px; display: flex; align-items: flex-start; gap: 12px;">
            <i class="ti ti-info-circle" style="color: #eab308; font-size: 20px; margin-top: 2px;"></i>
            <div style="font-size: 13px; line-height: 1.5; color: #fef08a;">
              <strong>Informasi Proteksi Keamanan Web CCTV:</strong><br/>
              Server <code>pantau.himatech.my.id</code> dilindungi oleh kebijakan <code>X-Frame-Options: SAMEORIGIN</code> (Cloudflare), sehingga browser menolak pemuatan langsung di dalam frame (muncul pesan <em>refused to connect</em>). 
              Gunakan tombol <strong>Luncurkan Layar CCTV (Pop-Out Studio)</strong> di bawah agar terbuka lancar di jendela monitor khusus!
            </div>
          </div>

          <!-- Quick Actions & Kredensial Deck -->
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin-bottom: 20px;">
            
            <!-- Box 1: Tombol Luncurkan Layar Pop-Out -->
            <div style="background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 10px; padding: 18px; display: flex; flex-direction: column; justify-content: space-between;">
              <div>
                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                  <span class="minimal-status-dot dot-active"></span>
                  <span style="font-weight: 700; font-size: 15px; color: #fff;">Layar Monitor CCTV</span>
                </div>
                <p style="font-size: 12.5px; color: rgba(255,255,255,0.7); margin-bottom: 14px;">
                  Buka jendela monitor mandiri (Pop-Out) beresolusi studio yang bebas dari blokir frame browser.
                </p>
              </div>

              <div style="display: flex; gap: 10px; flex-wrap: wrap;">
                <button 
                  class="btn btn-primary" 
                  style="font-size: 13px; padding: 10px 18px; display: inline-flex; align-items: center; gap: 8px; font-weight: 600;"
                  @click="openPopout(ext.site_url)"
                >
                  <i class="ti ti-external-link" style="font-size: 16px;"></i>
                  <span>Luncurkan Layar CCTV</span>
                </button>

                <a 
                  :href="ext.site_url" 
                  target="_blank" 
                  class="btn btn-secondary" 
                  style="font-size: 13px; padding: 10px 14px; text-decoration: none; color: #fff; background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2);"
                >
                  <i class="ti ti-browser"></i> Tab Baru
                </a>
              </div>
            </div>

            <!-- Box 2: Kartu Kredensial Login Cepat -->
            <div style="background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 10px; padding: 18px;">
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <div style="font-weight: 700; font-size: 14px; display: flex; align-items: center; gap: 6px;">
                  <i class="ti ti-key" style="color: var(--primary);"></i>
                  <span>Kredensial Akun Tersimpan</span>
                </div>
                <button class="btn btn-secondary" style="font-size: 11px; padding: 2px 8px;" @click="startEditExternal(ext)">
                  <i class="ti ti-pencil"></i> Ubah
                </button>
              </div>

              <div style="display: flex; flex-direction: column; gap: 10px;">
                <!-- Username Row -->
                <div style="display: flex; justify-content: space-between; align-items: center; background: rgba(0,0,0,0.3); padding: 8px 12px; border-radius: 6px;">
                  <div>
                    <span style="font-size: 11px; color: rgba(255,255,255,0.6); display: block;">Username</span>
                    <strong style="font-size: 13.5px; font-family: monospace; color: #fff;">
                      {{ ext.username || '(belum diisi)' }}
                    </strong>
                  </div>
                  <button 
                    v-if="ext.username" 
                    class="btn btn-primary" 
                    style="padding: 4px 10px; font-size: 11px;"
                    @click="copyToClip(ext.username)"
                    title="Salin Username"
                  >
                    <i class="ti ti-copy"></i> Salin
                  </button>
                </div>

                <!-- Password Row -->
                <div style="display: flex; justify-content: space-between; align-items: center; background: rgba(0,0,0,0.3); padding: 8px 12px; border-radius: 6px;">
                  <div>
                    <span style="font-size: 11px; color: rgba(255,255,255,0.6); display: block;">Password</span>
                    <strong style="font-size: 13.5px; font-family: monospace; color: #fff;">
                      {{ showPassId === ext.id ? (ext.password || '(belum diisi)') : '••••••••••••' }}
                    </strong>
                  </div>
                  <div style="display: flex; gap: 6px;">
                    <button 
                      class="btn btn-secondary" 
                      style="padding: 4px 8px; font-size: 11px; background: rgba(255,255,255,0.1); color: #fff; border: 1px solid rgba(255,255,255,0.2);"
                      @click="showPassId = showPassId === ext.id ? null : ext.id"
                      title="Lihat Password"
                    >
                      <i :class="showPassId === ext.id ? 'ti ti-eye-off' : 'ti ti-eye'"></i>
                    </button>
                    <button 
                      v-if="ext.password" 
                      class="btn btn-primary" 
                      style="padding: 4px 10px; font-size: 11px;"
                      @click="copyToClip(ext.password)"
                      title="Salin Password"
                    >
                      <i class="ti ti-copy"></i> Salin
                    </button>
                  </div>
                </div>
              </div>
            </div>

          </div>

          <!-- Iframe Tester Toggle (Bagi pengguna yang tetap ingin mengetes iframe) -->
          <div style="border-top: 1px solid rgba(255,255,255,0.1); padding-top: 14px;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span style="font-size: 12px; color: rgba(255,255,255,0.6);">
                <i class="ti ti-device-desktop"></i> Mode Semat Langsung (Embedded Iframe Preview)
              </span>
              <button 
                class="btn btn-secondary" 
                style="font-size: 11px; padding: 3px 8px; background: rgba(255,255,255,0.1); color: #fff; border: 1px solid rgba(255,255,255,0.2);"
                @click="showIframePreview = !showIframePreview"
              >
                {{ showIframePreview ? 'Sembunyikan Iframe' : 'Tampilkan Iframe Preview' }}
              </button>
            </div>

            <div v-if="showIframePreview" style="margin-top: 12px; border-radius: 8px; overflow: hidden; border: 1px solid rgba(255,255,255,0.2); aspect-ratio: 16/9; background: #000;">
              <iframe 
                :src="ext.site_url" 
                style="width: 100%; height: 100%; border: none;"
                allow="fullscreen; autoplay; camera; microphone"
              ></iframe>
            </div>
          </div>

        </div>
        <div v-else style="padding: 30px; text-align: center; color: var(--text-gray);">
          <i class="ti ti-eye-off" style="font-size: 28px; display: block; margin-bottom: 8px;"></i>
          CCTV Eksternal ini sedang dinonaktifkan.
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
const route = useRoute()
const router = useRouter()
const { apiFetch, backendBase } = useApi()
const { showSuccess, showError, showConfirm } = useAlertPopup()

// ---- Tab State ----
const activeTab = ref(route.query.tab === 'external' || route.query.tab === 'himatech' ? 'external' : 'local')

const switchTab = (tab) => {
  activeTab.value = tab
  router.replace({ query: { ...route.query, tab } })
}

watch(() => route.query.tab, (newTab) => {
  if (newTab === 'external' || newTab === 'himatech') {
    activeTab.value = 'external'
  } else if (newTab === 'local') {
    activeTab.value = 'local'
  }
})

// ---- Local CCTV State ----
const camerasList = ref([])
const eventsList = ref([])
const gridCols = ref(2)
const streamTimestamp = ref(Date.now())

const showAddModal = ref(false)
const isAddingCam = ref(false)

const alertMessage = ref('')
const alertSuccess = ref(true)

const newCam = reactive({
  name: '',
  location: '',
  stream_url: ''
})

const showAlert = (msg, success = true) => {
  if (success) {
    showSuccess(msg, 'Kamera CCTV')
  } else {
    showError(msg, 'Terjadi Kesalahan')
  }
}

const isRefreshing = ref(false)

const refreshStreams = async () => {
  isRefreshing.value = true
  streamTimestamp.value = Date.now()
  try {
    await Promise.all([loadCameras(), loadEvents()])
    showSuccess('Feed kamera CCTV dan log aktivitas berhasil disegarkan! 📹', 'Stream Diperbarui')
  } catch (err) {
    console.error(err)
    showError('Gagal menyegarkan stream CCTV: ' + (err?.data?.detail || err.message), 'Gagal Refresh')
  } finally {
    isRefreshing.value = false
  }
}

const loadCameras = async () => {
  try {
    const res = await apiFetch('/cctv/cameras')
    camerasList.value = res
  } catch (err) {
    console.error(err)
  }
}

const loadEvents = async () => {
  try {
    const res = await apiFetch('/cctv/events')
    eventsList.value = res
  } catch (err) {
    console.error(err)
  }
}

const handleAddCamera = async () => {
  isAddingCam.value = true
  try {
    await apiFetch('/cctv/cameras', {
      method: 'POST',
      body: newCam
    })
    showAlert('Kamera baru berhasil ditambahkan!')
    newCam.name = ''
    newCam.location = ''
    newCam.stream_url = ''
    showAddModal.value = false
    await loadCameras()
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal menambahkan kamera', false)
  } finally {
    isAddingCam.value = false
  }
}

const toggleRecord = async (camId) => {
  try {
    const res = await apiFetch(`/cctv/${camId}/toggle-record`, { method: 'POST' })
    showAlert(`Status rekam kamera #${camId} diubah!`)
    await loadCameras()
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal mengubah status rekam', false)
  }
}

const triggerAlarm = async (camId) => {
  try {
    await apiFetch(`/cctv/${camId}/trigger-alarm`, {
      method: 'POST',
      body: { note: 'Uji Coba Alarm Sensor Gerak Manual' }
    })
    showAlert('Alarm gerakan berhasil dipicu! Snapshot tersimpan.')
    await loadEvents()
    refreshStreams()
  } catch (err) {
    showAlert(err?.data?.detail || 'Gagal memicu alarm', false)
  }
}

const takeSnapshot = (camId) => {
  window.open(`${backendBase}/api/cctv/${camId}/snapshot`, '_blank')
}


// ---- External CCTV State ----
const externalList = ref([])
const showExtAddForm = ref(false)
const isSavingExt = ref(false)
const visibleCredPanel = ref(null)
const showPassId = ref(null)
const editExtId = ref(null)
const showIframePreview = ref(false)

const openPopout = (url) => {
  const width = 1200
  const height = 750
  const left = window.screen?.width ? (window.screen.width - width) / 2 : 100
  const top = window.screen?.height ? (window.screen.height - height) / 2 : 100
  window.open(
    url,
    'CCTV_Popout',
    `width=${width},height=${height},top=${top},left=${left},resizable=yes,scrollbars=yes,status=no`
  )
}

const newExt = reactive({
  name: '',
  site_url: '',
  username: '',
  password: '',
  notes: ''
})

const editExt = reactive({
  name: '',
  site_url: '',
  username: '',
  password: '',
  notes: ''
})

const loadExternalCCTV = async () => {
  try {
    const res = await apiFetch('/cctv/external')
    if (res && res.length > 0) {
      externalList.value = res
    } else {
      // Default pre-filled jika database belum ada data
      externalList.value = [{
        id: 1,
        name: 'Pantau Himatech',
        site_url: 'https://pantau.himatech.my.id',
        username: '',
        password: '',
        notes: 'CCTV monitoring dari pantau.himatech.my.id — simpan kredensial login di sini.',
        is_active: true
      }]
    }
  } catch (err) {
    console.warn('Gagal memuat CCTV Eksternal dari API, menggunakan data default:', err)
    if (externalList.value.length === 0) {
      externalList.value = [{
        id: 1,
        name: 'Pantau Himatech',
        site_url: 'https://pantau.himatech.my.id',
        username: '',
        password: '',
        notes: 'CCTV monitoring dari pantau.himatech.my.id — simpan kredensial login di sini.',
        is_active: true
      }]
    }
  }
}

const handleAddExternal = async () => {
  isSavingExt.value = true
  try {
    await apiFetch('/cctv/external', {
      method: 'POST',
      body: { ...newExt }
    })
    showSuccess('CCTV Eksternal berhasil ditambahkan! 🌐', 'CCTV Eksternal')
    newExt.name = ''
    newExt.site_url = ''
    newExt.username = ''
    newExt.password = ''
    newExt.notes = ''
    showExtAddForm.value = false
    await loadExternalCCTV()
  } catch (err) {
    showError(err?.data?.detail || 'Gagal menambahkan CCTV Eksternal', 'Gagal Menyimpan')
  } finally {
    isSavingExt.value = false
  }
}

const startEditExternal = (ext) => {
  editExtId.value = ext.id
  editExt.name = ext.name
  editExt.site_url = ext.site_url
  editExt.username = ext.username || ''
  editExt.password = ext.password || ''
  editExt.notes = ext.notes || ''
}

const handleUpdateExternal = async () => {
  isSavingExt.value = true
  try {
    await apiFetch(`/cctv/external/${editExtId.value}`, {
      method: 'PUT',
      body: { ...editExt }
    })
    showSuccess('CCTV Eksternal berhasil diperbarui! ✅', 'CCTV Eksternal')
    editExtId.value = null
    await loadExternalCCTV()
  } catch (err) {
    showError(err?.data?.detail || 'Gagal memperbarui CCTV Eksternal', 'Gagal Update')
  } finally {
    isSavingExt.value = false
  }
}

const handleDeleteExternal = async (id, name) => {
  const confirmed = await showConfirm(
    `Yakin ingin menghapus CCTV Eksternal "${name}"? Data akan dihapus permanen.`,
    { title: 'Hapus CCTV Eksternal', type: 'error', confirmText: 'Ya, Hapus', confirmBtnClass: 'btn-danger' }
  )
  if (!confirmed) return
  try {
    await apiFetch(`/cctv/external/${id}`, { method: 'DELETE' })
    showSuccess(`CCTV Eksternal "${name}" berhasil dihapus!`, 'Berhasil Dihapus')
    await loadExternalCCTV()
  } catch (err) {
    showError(err?.data?.detail || 'Gagal menghapus', 'Gagal Hapus')
  }
}

const toggleCredentialPanel = (id) => {
  visibleCredPanel.value = visibleCredPanel.value === id ? null : id
}

const copyToClip = async (text) => {
  try {
    await navigator.clipboard.writeText(text)
    showSuccess('Teks berhasil disalin ke clipboard! 📋', 'Disalin')
  } catch {
    showError('Gagal menyalin teks', 'Clipboard Error')
  }
}

// ---- Load on mount ----
onMounted(() => {
  loadCameras()
  loadEvents()
  loadExternalCCTV()
})
</script>
