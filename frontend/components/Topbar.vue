<template>
  <header class="topbar">
    <!-- Topbar Left -->
    <div class="topbar-left">
      <!-- Toggle Tombol Sidebar -->
      <button class="sidebar-toggle-btn" @click="toggleSidebar" title="Ciutkan / Lebarkan Sidebar">
        <i class="ti ti-menu-2"></i>
      </button>

      <!-- Spotlight Search Bar -->
      <div class="search-container">
        <div class="search-bar">
          <i class="ti ti-search search-icon"></i>
          <input 
            type="text" 
            placeholder="Cari perangkat, video, jadwal rutinitas..." 
            v-model="searchQuery"
          />
        </div>
      </div>
    </div>

    <!-- Topbar Right / User Actions -->
    <div class="user-actions">
      <!-- Quick Action: Pemotong Video -->
      <NuxtLink 
        to="/video-cutter" 
        class="quick-action-btn"
        title="Buka Pemotong Video Cepat"
      >
        <i class="ti ti-scissors"></i>
        <span class="action-text">Potong Video</span>
      </NuxtLink>

      <!-- Active Scene Badge (Pulse) -->
      <div class="active-scene-badge">
        <span class="pulse-dot"></span>
        <span>Selamat Pagi</span>
      </div>

      <!-- Theme Toggle (Dark / Light) -->
      <button 
        class="icon-btn" 
        @click="toggleTheme" 
        :title="isDark ? 'Ganti ke Mode Terang' : 'Ganti ke Mode Gelap'"
      >
        <i :class="isDark ? 'ti ti-sun text-warning' : 'ti ti-moon text-muted'"></i>
      </button>

      <!-- Notification Bell -->
      <button class="icon-btn relative-btn" title="Notifikasi Project YOU">
        <i class="ti ti-bell"></i>
        <span class="bell-dot"></span>
      </button>

      <!-- User Profile Pill -->
      <div class="profile-pill" @click="navigateTo('/rbac')" title="Pengaturan Akun Pengguna">
        <div class="avatar-box">
          {{ userAvatarText }}
          <span class="status-indicator"></span>
        </div>
        <div class="profile-text">
          <span class="profile-name">
            {{ userDisplayName }}
          </span>
          <span class="profile-role">
            {{ userRoleName }}
          </span>
        </div>
      </div>

      <!-- Tombol Logout -->
      <button 
        @click="logout" 
        class="logout-btn" 
        title="Keluar dari Akun (Logout)"
      >
        <i class="ti ti-logout"></i>
        <span class="logout-text">Keluar</span>
      </button>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const { user, logout } = useAuth()
const isCollapsed = useState('sidebar_collapsed', () => false)
const isDark = ref(false)
const searchQuery = ref('')

const toggleSidebar = () => {
  isCollapsed.value = !isCollapsed.value
}

const toggleTheme = () => {
  isDark.value = !isDark.value
  if (import.meta.client) {
    if (isDark.value) {
      document.documentElement.setAttribute('data-theme', 'dark')
      localStorage.setItem('theme', 'dark')
    } else {
      document.documentElement.removeAttribute('data-theme')
      localStorage.setItem('theme', 'light')
    }
  }
}

onMounted(() => {
  if (import.meta.client) {
    const saved = localStorage.getItem('theme')
    if (saved === 'dark') {
      isDark.value = true
      document.documentElement.setAttribute('data-theme', 'dark')
    }
  }
})

const userDisplayName = computed(() => {
  return user.value?.display_name || user.value?.full_name || user.value?.username || 'Teras Master'
})

const userAvatarText = computed(() => {
  if (user.value?.avatar_text) return user.value.avatar_text
  if (user.value?.kode) return user.value.kode.slice(0, 3)
  if (user.value?.username) return user.value.username.slice(0, 2).toUpperCase()
  return 'ADM'
})

const userRoleName = computed(() => {
  if (user.value?.role) return user.value.role.replace('_', ' ').toUpperCase()
  if (user.value?.roles && user.value.roles.length > 0) return user.value.roles[0]
  return 'SUPER ADMIN'
})
</script>

