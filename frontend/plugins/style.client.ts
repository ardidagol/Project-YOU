import StyleHelper from '~/assets/js/style.js'

export default defineNuxtPlugin(() => {
  if (import.meta.client) {
    StyleHelper.init()
  }

  return {
    provide: {
      style: StyleHelper
    }
  }
})
