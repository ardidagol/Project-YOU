import { reactive, readonly } from 'vue'

export type PopupType = 'success' | 'error' | 'warning' | 'info'

export interface PopupState {
  show: boolean
  title: string
  message: string
  type: PopupType
  isConfirm: boolean
  confirmText: string
  cancelText: string
  confirmBtnClass: string
  resolve: ((val: boolean) => void) | null
}

const state = reactive<PopupState>({
  show: false,
  title: '',
  message: '',
  type: 'info',
  isConfirm: false,
  confirmText: 'Mengerti',
  cancelText: 'Batal',
  confirmBtnClass: 'btn-primary',
  resolve: null
})

export const useAlertPopup = () => {
  const showPopup = (
    message: string,
    type: PopupType = 'info',
    title?: string,
    confirmText: string = 'Mengerti'
  ): Promise<boolean> => {
    return new Promise((resolve) => {
      state.message = message
      state.type = type
      state.isConfirm = false
      state.confirmText = confirmText
      state.confirmBtnClass = type === 'error' ? 'btn-danger' : 'btn-primary'
      state.title = title || (
        type === 'success' ? 'Operasi Berhasil' :
        type === 'error' ? 'Terjadi Kesalahan' :
        type === 'warning' ? 'Perhatian' : 'Pemberitahuan'
      )
      state.resolve = resolve
      state.show = true
    })
  }

  const showConfirm = (
    message: string,
    options?: {
      title?: string
      type?: PopupType
      confirmText?: string
      cancelText?: string
      confirmBtnClass?: string
    }
  ): Promise<boolean> => {
    return new Promise((resolve) => {
      const type = options?.type || 'warning'
      state.message = message
      state.type = type
      state.isConfirm = true
      state.title = options?.title || (
        type === 'error' ? 'Konfirmasi Tindakan' :
        type === 'warning' ? 'Konfirmasi' : 'Pemberitahuan'
      )
      state.confirmText = options?.confirmText || 'Ya, Lanjutkan'
      state.cancelText = options?.cancelText || 'Batal'
      state.confirmBtnClass = options?.confirmBtnClass || (type === 'error' ? 'btn-danger' : 'btn-primary')
      state.resolve = resolve
      state.show = true
    })
  }

  const showSuccess = (message: string, title?: string) => showPopup(message, 'success', title)
  const showError = (message: string, title?: string) => showPopup(message, 'error', title)
  const showWarning = (message: string, title?: string) => showPopup(message, 'warning', title)
  const showInfo = (message: string, title?: string) => showPopup(message, 'info', title)

  const handleConfirm = () => {
    state.show = false
    if (state.resolve) {
      state.resolve(true)
      state.resolve = null
    }
  }

  const handleCancel = () => {
    state.show = false
    if (state.resolve) {
      state.resolve(false)
      state.resolve = null
    }
  }

  return {
    popupState: readonly(state),
    showPopup,
    showConfirm,
    showSuccess,
    showError,
    showWarning,
    showInfo,
    handleConfirm,
    handleCancel
  }
}
