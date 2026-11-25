<template>
  <aside class="sidebar-wrapper" :class="{ 'collapsed': isCollapsed }">
    <!-- Area Logo & Brand Project YOU -->
    <div class="logo-area">
      <NuxtLink to="/" class="brand-link">
        <div class="brand-logo-box">
          <i class="ti ti-sparkles"></i>
        </div>
        <div v-if="!isCollapsed" class="brand-text">
          <span class="brand-name">Project YOU</span>
          <span class="brand-sub">HOME & MEDIA HUB</span>
        </div>
      </NuxtLink>
    </div>

    <!-- Role Notice Badge (Viewer mode) -->
    <div v-if="!isCollapsed && (user?.role === 'viewer' || user?.roles?.includes('VIEWER'))" class="viewer-notice-badge">
      <i class="ti ti-eye"></i>
      <span>Mode Baca-Saja (Viewer)</span>
    </div>

    <!-- Navigasi Menu Sidebar -->
    <nav class="sidebar">
      <ul class="sidebar-menu">
        <li class="menu-section-label" v-if="!isCollapsed">
          <span>UTAMA</span>
        </li>

        <!-- Menu Dashboard -->
        <li :class="{ 'active': route.path === '/' }">
          <NuxtLink to="/" :title="isCollapsed ? 'Dashboard' : ''">
            <span class="menu-icon">
              <i class="ti ti-layout-dashboard"></i>
            </span>
            <span v-if="!isCollapsed" class="menu-label">Dashboard</span>
          </NuxtLink>
        </li>

        <!-- Menu Kontrol Rumah (Teras Studio) -->
        <li :class="{ 'active': route.path === '/home-control' || route.path === '/home' }">
          <NuxtLink to="/home-control" :title="isCollapsed ? 'Kontrol Rumah' : ''">
            <span class="menu-icon">
              <i class="ti ti-home"></i>
            </span>
            <span v-if="!isCollapsed" class="menu-label">Kontrol Rumah</span>
          </NuxtLink>
        </li>

        <!-- Menu Pemotong Video (Teras Studio) -->
        <li :class="{ 'active': route.path === '/video-cutter' || route.path === '/video-editor' }">
          <NuxtLink to="/video-cutter" :title="isCollapsed ? 'Pemotong Video' : ''">
            <span class="menu-icon">
              <i class="ti ti-scissors"></i>
            </span>
            <span v-if="!isCollapsed" class="menu-label">Pemotong Video</span>
          </NuxtLink>
        </li>

        <li class="menu-section-label" v-if="!isCollapsed">
          <span>MEDIA & JADWAL</span>
        </li>

        <!-- Menu YouTube Studio -->
        <li :class="{ 'active': route.path === '/youtube' }">
          <NuxtLink to="/youtube" :title="isCollapsed ? 'YouTube Studio' : ''">
            <span class="menu-icon">
              <i class="ti ti-video"></i>
            </span>
            <span v-if="!isCollapsed" class="menu-label">YouTube Studio</span>
          </NuxtLink>
        </li>

        <!-- Menu Smart Scheduler (Teras Studio) -->
        <li :class="{ 'active': route.path === '/scheduler' }">
          <NuxtLink to="/scheduler" :title="isCollapsed ? 'Smart Scheduler' : ''">
            <span class="menu-icon">
              <i class="ti ti-calendar"></i>
            </span>
            <span v-if="!isCollapsed" class="menu-label">Smart Scheduler</span>
          </NuxtLink>
        </li>

        <li class="menu-section-label" v-if="!isCollapsed">
          <span>SECURITY & NETWORK</span>
        </li>

        <!-- Menu CCTV Monitor -->
        <li :class="{ 'active': route.path === '/cctv' && route.query.tab !== 'external' }">
          <NuxtLink to="/cctv" :title="isCollapsed ? 'CCTV Monitor' : ''">
            <span class="menu-icon">
              <i class="ti ti-camera"></i>
            </span>
            <span v-if="!isCollapsed" class="menu-label">CCTV Monitor</span>
          </NuxtLink>
        </li>

        <!-- Menu CCTV Pantau Himatech (External Web) -->
        <li :class="{ 'active': route.path === '/cctv' && route.query.tab === 'external' }">
          <NuxtLink to="/cctv?tab=external" :title="isCollapsed ? 'Pantau Himatech' : ''">
            <span class="menu-icon">
              <i class="ti ti-world"></i>
            </span>
            <span v-if="!isCollapsed" class="menu-label">Pantau Himatech</span>
          </NuxtLink>
        </li>

        <!-- Menu Network Monitor -->
        <li :class="{ 'active': route.path === '/network' }">
          <NuxtLink to="/network" :title="isCollapsed ? 'Network Monitor' : ''">
            <span class="menu-icon">
              <i class="ti ti-router"></i>
            </span>
            <span v-if="!isCollapsed" class="menu-label">Network Monitor</span>
          </NuxtLink>
        </li>

        <li class="menu-section-label" v-if="!isCollapsed">
          <span>SISTEM</span>
        </li>

        <!-- Menu Pengaturan & User (RBAC) -->
        <li :class="{ 'active': route.path === '/rbac' || route.path === '/settings' }">
          <NuxtLink to="/rbac" :title="isCollapsed ? 'Pengaturan & User' : ''">
            <span class="menu-icon">
              <i class="ti ti-settings"></i>
            </span>
            <span v-if="!isCollapsed" class="menu-label">Pengaturan & User</span>
          </NuxtLink>
        </li>

        <!-- Tombol Logout -->
        <li>
          <a @click.prevent="logout" class="logout-link" :title="isCollapsed ? 'Keluar' : ''">
            <span class="menu-icon text-danger">
              <i class="ti ti-logout"></i>
            </span>
            <span v-if="!isCollapsed" class="menu-label text-danger font-semibold">Keluar (Logout)</span>
          </a>
        </li>
      </ul>
    </nav>
  </aside>
</template>

<script setup>
const route = useRoute()
const { user, logout } = useAuth()
const isCollapsed = useState('sidebar_collapsed', () => false)
</script>

