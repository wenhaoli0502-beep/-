<template>
  <Teleport to="body">
    <TransitionGroup name="toast" tag="div" class="toast-container">
      <div
        v-for="item in toasts"
        :key="item.id"
        class="toast-item"
        :class="[`toast-${item.type}`]"
        @click="item.dismissible && dismiss(item.id)"
      >
        <span class="toast-icon">
          <svg v-if="item.type === 'success'" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
          <svg v-else-if="item.type === 'error'" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>
          <svg v-else-if="item.type === 'warning'" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
          <svg v-else width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>
        </span>
        <span class="toast-message">{{ item.message }}</span>
        <button v-if="item.dismissible !== false" class="toast-close" @click.stop="dismiss(item.id)">&times;</button>
      </div>
    </TransitionGroup>
  </Teleport>
</template>

<script setup>
import { ref } from 'vue'

let nextId = 0
const toasts = ref([])
const DEFAULT_DURATION = 3500

function add(message, type = 'info', duration = DEFAULT_DURATION) {
  const id = ++nextId
  toasts.value.push({ id, message, type, dismissible: true })
  if (duration > 0) {
    setTimeout(() => dismiss(id), duration)
  }
  return id
}

function dismiss(id) {
  const idx = toasts.value.findIndex(t => t.id === id)
  if (idx > -1) toasts.value.splice(idx, 1)
}

function success(message, duration) { return add(message, 'success', duration) }
function error(message, duration) { return add(message, 'error', duration ?? 6000) }
function warning(message, duration) { return add(message, 'warning', duration ?? 4500) }
function info(message, duration) { return add(message, 'info', duration) }

// 全局挂载，方便非组件代码调用
if (typeof window !== 'undefined') {
  window.$toast = { success, error, warning, info, add, dismiss }
}

defineExpose({ success, error, warning, info, add, dismiss })
</script>

<style scoped>
.toast-container {
  position: fixed;
  top: 1rem;
  right: 1rem;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  pointer-events: none;
  max-width: 400px;
  width: calc(100% - 2rem);
}

.toast-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1rem;
  border-radius: 12px;
  backdrop-filter: blur(16px);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12);
  pointer-events: all;
  cursor: pointer;
  font-size: 0.9rem;
  line-height: 1.4;
  transition: transform 0.15s ease;
}

.toast-item:hover {
  transform: scale(1.02);
}

.toast-success {
  background: rgba(240, 253, 244, 0.95);
  border: 1px solid rgba(34, 197, 94, 0.3);
  color: #166534;
}

.toast-error {
  background: rgba(254, 242, 242, 0.95);
  border: 1px solid rgba(239, 68, 68, 0.3);
  color: #991b1b;
}

.toast-warning {
  background: rgba(255, 251, 235, 0.95);
  border: 1px solid rgba(245, 158, 11, 0.3);
  color: #92400e;
}

.toast-info {
  background: rgba(255, 252, 248, 0.95);
  border: 1px solid rgba(143, 117, 87, 0.2);
  color: #4f4338;
}

.toast-icon {
  flex-shrink: 0;
  display: flex;
  align-items: center;
}

.toast-message {
  flex: 1;
  min-width: 0;
  word-break: break-word;
}

.toast-close {
  flex-shrink: 0;
  width: 24px;
  height: 24px;
  border: none;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.08);
  color: inherit;
  font-size: 1.1rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0.6;
  transition: opacity 0.15s;
}
.toast-close:hover { opacity: 1; }

/* ── 进出动画 ── */
.toast-enter-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.toast-leave-active {
  transition: all 0.2s ease-in;
}
.toast-enter-from {
  opacity: 0;
  transform: translateX(100%);
}
.toast-leave-to {
  opacity: 0;
  transform: translateX(100%);
}
</style>
