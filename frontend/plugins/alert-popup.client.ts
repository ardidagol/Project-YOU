export default defineNuxtPlugin(() => {
  const { showPopup } = useAlertPopup()

  if (import.meta.client) {
    // Override window.alert agar seluruh alert di browser dialihkan ke Popup Modal elegan
    window.alert = (message: any) => {
      showPopup(String(message), 'info', 'Pemberitahuan')
    }
  }
})
