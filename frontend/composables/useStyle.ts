import { ref, onMounted } from 'vue'
import StyleHelper, { isDarkMode, toggleDarkMode, setDarkMode, showToast } from '~/assets/js/style.js'

export const useStyle = () => {
  const isDark = ref(false)

  onMounted(() => {
    if (import.meta.client) {
      isDark.value = isDarkMode()
      window.addEventListener('style:themeChanged', (e: any) => {
        isDark.value = e.detail?.isDark ?? false
      })
    }
  })

  return {
    isDark,
    toggleDarkMode,
    setDarkMode,
    toast: showToast,
    style: StyleHelper
  }
}
