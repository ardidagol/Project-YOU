<template>
  <Teleport to="body">
    <div
      v-if="popupState.show"
      class="popup-modal-backdrop"
      @click.self="onBackdropClick"
      role="dialog"
      aria-modal="true"
    >
      <div class="popup-modal-dialog">
        <div class="popup-modal-icon-wrapper" :class="popupState.type">
          <i :class="modalIcon"></i>
        </div>
        <h4 class="popup-modal-title">{{ popupState.title }}</h4>
        <p class="popup-modal-desc">{{ popupState.message }}</p>
        <div class="popup-modal-actions">
          <button
            v-if="popupState.isConfirm"
            type="button"
            class="popup-modal-btn btn-secondary"
            @click="handleCancel"
          >
            {{ popupState.cancelText }}
          </button>
          <button
            type="button"
            class="popup-modal-btn"
            :class="popupState.confirmBtnClass"
            @click="handleConfirm"
          >
            {{ popupState.confirmText }}
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { computed, onMounted, onUnmounted } from 'vue'

const { popupState, handleConfirm, handleCancel } = useAlertPopup()

const modalIcon = computed(() => {
  switch (popupState.type) {
    case 'success':
      return 'ti ti-circle-check'
    case 'error':
      return 'ti ti-alert-triangle'
    case 'warning':
      return 'ti ti-alert-circle'
    case 'info':
    default:
      return 'ti ti-info-circle'
  }
})

const onBackdropClick = () => {
  if (popupState.isConfirm) {
    handleCancel()
  } else {
    handleConfirm()
  }
}

onMounted(() => {
  const onKeydown = (e) => {
    if (e.key === 'Escape' && popupState.show) {
      if (popupState.isConfirm) {
        handleCancel()
      } else {
        handleConfirm()
      }
    } else if (e.key === 'Enter' && popupState.show) {
      handleConfirm()
    }
  }
  window.addEventListener('keydown', onKeydown)
  onUnmounted(() => {
    window.removeEventListener('keydown', onKeydown)
  })
})
</script>
