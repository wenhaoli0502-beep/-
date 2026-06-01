<template>
  <div class="chat-mode">
    <div class="chat-container">
      <!-- 顶栏：当前模型只读显示 -->
      <div class="dialog-toolbar">
        <div class="chat-model-display">
          <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 11H5m14 0a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-6a2 2 0 0 1 2-2m14 0V9a2 2 0 0 0-2-2M5 11V9a2 2 0 0 1 2-2m0 0V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v2M7 7h10"/></svg>
          <span class="chat-model-label">正在使用</span>
          <span class="chat-model-name">{{ currentModelName }}</span>
        </div>
      </div>

      <!-- 对话历史 -->
      <div ref="chatHistoryRef" class="chat-history">
        <div v-for="(message, index) in messages" :key="message.id || index" class="chat-message" :class="message.role">
          <div class="message-content">
            <div class="message-text" v-if="message.type === 'text'">{{ message.content }}</div>
            <div class="message-image" v-if="message.type === 'image'">
              <img :src="message.content" alt="生成的图像" @dblclick="$emit('preview-image', message.content)" />
            </div>
            <div class="message-status" v-if="message.status">{{ message.status }}</div>
          </div>
        </div>
      </div>

      <!-- 输入区 -->
      <div class="chat-input-area">
        <input
          type="text"
          :value="inputText"
          class="chat-input"
          placeholder="输入文字描述或一句诗，回车发送"
          @input="$emit('update:inputText', $event.target.value)"
          @keyup.enter="$emit('send')"
        />
        <button class="send-btn" @click="$emit('send')" :disabled="!canSend" aria-label="发送">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  messages: { type: Array, default: () => [] },
  inputText: { type: String, default: '' },
  availableModels: { type: Object, default: () => ({}) },
  selectedModel: { type: String, default: 'sd-txt2img' }
})

const emit = defineEmits([
  'update:inputText', 'send', 'preview-image'
])

const chatHistoryRef = ref(null)

const currentModelName = computed(() => {
  const providers = Object.values(props.availableModels)
  const models = providers[0] || {}
  return models[props.selectedModel]?.name || '加载中...'
})

const canSend = computed(() => props.inputText && props.inputText.trim())

defineExpose({ chatHistoryRef })
</script>

<style scoped>
.chat-mode {
  width: 100%; display: flex; justify-content: center; align-items: center;
  min-height: calc(100vh - 180px); margin-top: 0; padding-top: 0.5rem;
}
.chat-container {
  width: 100%; max-width: 900px; height: 80vh; display: flex; flex-direction: column;
  background: rgba(255, 251, 246, 0.85); border-radius: var(--radius-5xl);
  border: 1px solid var(--border-color); backdrop-filter: blur(12px);
  box-shadow: var(--shadow-xl); overflow: hidden;
}
.dialog-toolbar {
  display: flex; align-items: center; gap: 0.5rem;
  padding: 0.5rem 1rem; border-bottom: 1px solid rgba(143, 117, 87, 0.1);
  background: var(--bg-glass-light);
}
.chat-model-display {
  display: flex; align-items: center; gap: 0.45rem;
  padding: 0.3rem 0.7rem;
  border: 1px solid var(--border-color-strong); border-radius: 999px;
  background: var(--bg-glass-light); color: var(--color-text-secondary);
  font-size: 0.78rem;
}
.chat-model-display svg { color: var(--color-primary); flex-shrink: 0; }
.chat-model-label { color: var(--color-text-hint); }
.chat-model-name { color: var(--color-primary); font-weight: 600; }

.chat-history {
  flex: 1; padding: 1.5rem; overflow-y: auto; display: flex; flex-direction: column; gap: 1rem;
}
.chat-message {
  max-width: 80%; padding: 1rem; border-radius: var(--radius-xl);
  animation: fadeIn 0.3s ease; display: inline-block;
}
.chat-message.user {
  align-self: flex-end; background: var(--color-primary-light);
  border: 1px solid rgba(198, 138, 60, 0.2); border-bottom-right-radius: 4px;
}
.chat-message.assistant {
  align-self: flex-start; background: rgba(255, 255, 255, 0.8);
  border: 1px solid var(--border-color-strong); border-bottom-left-radius: 4px;
}
.chat-message.assistant:has(.message-image) { padding: 0.5rem; }

.message-content { display: flex; flex-direction: column; gap: 0.5rem; }
.message-text { font-size: 0.95rem; line-height: 1.6; color: var(--color-text-secondary); word-wrap: break-word; }
.message-image { max-width: 280px; max-height: 280px; border-radius: var(--radius-xl); overflow: hidden; }
.message-image img { width: 100%; height: 100%; object-fit: cover; display: block; cursor: pointer; }
.message-status { font-size: 0.8rem; color: var(--color-text-hint); font-style: italic; }

.chat-input-area {
  padding: 1rem 1.5rem; border-top: 1px solid var(--border-color);
  background: rgba(255, 255, 255, 0.9); display: flex; gap: 0.75rem; align-items: center;
}
.chat-input {
  flex: 1; height: 48px; padding: 0 1rem; border-radius: var(--radius-6xl);
  border: 1px solid rgba(143, 117, 87, 0.2); background: rgba(255, 255, 255, 0.9);
  color: #241c16; font-size: 0.95rem; transition: border-color var(--transition-slow);
}
.chat-input:focus { outline: none; border-color: var(--border-color-focus); box-shadow: 0 0 0 2px var(--color-primary-light); }
.chat-input::placeholder { color: var(--color-text-hint); }

.send-btn {
  width: 48px; height: 48px; border-radius: 50%; border: none;
  background: linear-gradient(135deg, var(--color-primary), var(--color-primary-hover));
  color: #fff; cursor: pointer; display: flex; align-items: center; justify-content: center;
  transition: all var(--transition-slow);
}
.send-btn:hover:not(:disabled) { transform: scale(1.05); box-shadow: var(--shadow-btn); }
.send-btn:disabled { opacity: 0.6; cursor: not-allowed; transform: none; }

@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

@media (max-width: 768px) {
  .chat-container { height: 60vh; }
}
</style>
