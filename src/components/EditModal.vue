<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="show" class="edit-overlay" @click.self="$emit('close')">
        <div class="edit-modal" @click.stop>
          <div class="modal-header">
            <h2>二次编辑</h2>
            <button class="close-btn" @click="$emit('close')" aria-label="关闭">
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
          </div>
          <div class="modal-body">
            <div class="edit-options">
              <div class="edit-option" @click="$emit('return-drawing')">
                <div class="option-icon">✏️</div>
                <div class="option-info">
                  <strong>编辑草图</strong>
                  <span>返回画板重新绘制</span>
                </div>
              </div>
              <div class="edit-option" @click="$emit('return-upload')">
                <div class="option-icon">📎</div>
                <div class="option-info">
                  <strong>更换图片</strong>
                  <span>上传新的草图图片</span>
                </div>
              </div>
              <div class="edit-option" @click="$emit('adjust-params')">
                <div class="option-icon">⚙️</div>
                <div class="option-info">
                  <strong>调整参数</strong>
                  <span>修改风格和画面参数</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
defineProps({ show: { type: Boolean, default: false } })
defineEmits(['close', 'return-drawing', 'return-upload', 'adjust-params'])
</script>

<style scoped>
.edit-overlay {
  position: fixed; inset: 0; z-index: var(--z-modal);
  background: var(--bg-overlay); backdrop-filter: blur(8px);
  display: flex; align-items: center; justify-content: center; padding: 2rem;
}
.edit-modal {
  background: rgba(255, 252, 248, 0.98);
  border-radius: var(--radius-6xl); max-width: 500px; width: 100%;
  position: relative;
}
.modal-header {
  padding: 1.5rem 1.5rem 0;
  display: flex; justify-content: space-between; align-items: center;
}
.modal-header h2 { margin: 0; font-size: 1.3rem; color: var(--color-text-primary); font-family: var(--font-serif); }
.close-btn {
  width: 36px; height: 36px; border-radius: 50%; border: none;
  background: rgba(30, 24, 19, 0.1); color: var(--color-text-secondary);
  cursor: pointer; display: flex; align-items: center; justify-content: center;
  transition: all var(--transition-slow);
}
.close-btn:hover { background: var(--bg-dark-btn); color: var(--color-text-on-primary); transform: scale(1.1); }
.modal-body { padding: 1.5rem; }
.edit-options { display: grid; gap: 0.75rem; }
.edit-option {
  display: flex; align-items: center; gap: 1rem; padding: 1rem;
  border-radius: var(--radius-3xl); border: 1px solid var(--border-color-strong);
  background: var(--bg-glass-light); cursor: pointer; transition: all var(--transition-base);
}
.edit-option:hover { background: var(--bg-card-solid); border-color: var(--border-color-emphasis); transform: translateX(4px); }
.option-icon {
  width: 44px; height: 44px; border-radius: var(--radius-xl);
  background: rgba(246, 234, 217, 0.95);
  display: flex; align-items: center; justify-content: center; font-size: 1.3rem; flex-shrink: 0;
}
.option-info { flex: 1; min-width: 0; }
.option-info strong { display: block; font-size: 1rem; color: var(--color-text-primary); margin-bottom: 0.25rem; }
.option-info span { display: block; font-size: 0.85rem; color: var(--color-text-muted); }

.modal-fade-enter-active { animation: fadeIn 0.3s ease; }
.modal-fade-leave-active { animation: fadeIn 0.3s ease reverse; }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
@keyframes slideUp { from { transform: translateY(30px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }
.edit-modal { animation: slideUp 0.3s ease; }

@media (max-width: 720px) {
  .edit-overlay { padding: 1rem; }
}
</style>
