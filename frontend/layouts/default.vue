<template>
  <div class="app-container">
    <!-- Komponen Sidebar Kiri -->
    <Sidebar />

    <!-- Konten Utama Kanan -->
    <div class="main-content">
      <!-- Topbar Header Bar -->
      <Topbar />

      <!-- Konten Halaman Aktif -->
      <main class="page-body">
        <slot />
      </main>
    </div>
  </div>
</template>

<script setup>
const { isAuthenticated } = useAuth()
const route = useRoute()

onMounted(() => {
  // Jika belum login dan bukan di halaman login, arahkan ke login
  if (!isAuthenticated.value && route.path !== '/login') {
    navigateTo('/login')
  }
})
</script>
