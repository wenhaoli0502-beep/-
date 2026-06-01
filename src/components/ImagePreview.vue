<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="show" class="preview-overlay" @click="$emit('close')">
        <div class="preview-modal" @click.stop>
          <button class="preview-close" @click="$emit('close')" aria-label="关闭预览">
            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
          <div class="preview-content">
            <img :src="image" alt="预览图片" class="preview-image" />
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
defineProps({
  show: { type: Boolean, default: false },
  image: { type: String, default: '' }
})

defineEmits(['close'])
</script>

<style scoped>
.preview-overlay {
  position: fixed;
  inset: 0;
  z-index: var(--z-modal);
  background: rgba(0, 0, 0, 0.9);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem;
}
.preview-modal { position: relative; max-width: 90vw; max-height: 90vh; }
.preview-content { display: flex; align-items: center; justify-content: center; }
.preview-image { max-width: 90vw; max-height: 85vh; object-fit: contain; border-radius: var(--radius-md); }
.preview-close {
  position: absolute; top: -40px; right: 0;
  background: rgba(255, 255, 255, 0.2); color: white;
  border: none; border-radius: 50%; width: 36px; height: 36px;
  display: flex; align-items: center; justify-content: center;
  cursor: pointer; transition: all var(--transition-base);
}
.preview-close:hover { background: rgba(255, 255, 255, 0.3); transform: scale(1.1); }

.modal-fade-enter-active { animation: fadeIn 0.3s ease; }
.modal-fade-leave-active { animation: fadeIn 0.3s ease reverse; }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
</style>
