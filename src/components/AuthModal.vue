<template>
  <Teleport to="body">
    <div v-if="show" class="modal-overlay" @click.self="close">
      <section class="auth-modal" aria-modal="true">
        <button class="close-btn" type="button" aria-label="关闭" @click="close">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>

        <div class="auth-visual"></div>

        <div class="auth-panel">
          <div class="auth-heading">
            <p class="auth-kicker">Poem Painting Studio</p>
            <h2>{{ mode === 'login' ? '手机号登录' : '手机号注册' }}</h2>
            <p>{{ mode === 'login' ? '登录后可保存和查看你的历史记录；未登录也能继续使用创作功能。' : '注册后即可保存个人头像、历史作品与过往对话记录。' }}</p>
          </div>

          <div class="modal-tabs" role="tablist">
            <button class="tab-btn" type="button" :class="{ active: mode === 'login' }" @click="switchMode('login')">
              登录
            </button>
            <button class="tab-btn" type="button" :class="{ active: mode === 'register' }" @click="switchMode('register')">
              注册
            </button>
          </div>

          <form class="auth-form" @submit.prevent="handleSubmit">
            <label class="form-field">
              <span>手机号</span>
              <input type="tel" v-model.trim="formData.phone" placeholder="输入11位手机号" maxlength="11" autocomplete="username" required />
            </label>

            <label class="form-field">
              <span>密码</span>
              <input
                type="password"
                v-model="formData.password"
                :placeholder="mode === 'register' ? '6-64 位密码' : '输入密码'"
                minlength="6"
                maxlength="64"
                :autocomplete="mode === 'register' ? 'new-password' : 'current-password'"
                required
              />
            </label>

            <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>

            <button type="submit" class="submit-btn" :disabled="isLoading">
              <span v-if="isLoading" class="loading-spinner"></span>
              {{ isLoading ? '处理中...' : (mode === 'login' ? '登录并保存历史' : '注册并登录') }}
            </button>
          </form>
        </div>
      </section>
    </div>
  </Teleport>
</template>

<script setup>
import { ref } from 'vue'
import { useUserStore } from '../stores/user'
import { authApi } from '../api'

defineProps({
  show: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['close', 'success'])

const { login, isLoading, error } = useUserStore()

const mode = ref('login')
const errorMsg = ref('')
const formData = ref({
  phone: '',
  password: ''
})

const PHONE_RE = /^1[3-9]\d{9}$/

const resetForm = () => {
  errorMsg.value = ''
  formData.value = { phone: '', password: '' }
}

const switchMode = (nextMode) => {
  mode.value = nextMode
  errorMsg.value = ''
}

const close = () => {
  resetForm()
  emit('close')
}

const handleSubmit = async () => {
  errorMsg.value = ''

  if (!PHONE_RE.test(formData.value.phone)) {
    errorMsg.value = '请输入有效的11位手机号（1[3-9] 开头）'
    return
  }
  if (!formData.value.password || formData.value.password.length < 6 || formData.value.password.length > 64) {
    errorMsg.value = '密码长度需为 6–64 位'
    return
  }

  try {
    if (mode.value === 'login') {
      await login({
        phone: formData.value.phone,
        password: formData.value.password
      })
    } else {
      // 清除旧错误状态，防止残留 error 阻断登录
      error.value = null
      await authApi.register({
        phone: formData.value.phone,
        password: formData.value.password
      })
      if (error.value) {
        errorMsg.value = error.value
        return
      }
      await login({
        phone: formData.value.phone,
        password: formData.value.password
      })
    }

    emit('success')
    close()
  } catch (err) {
    errorMsg.value = err.message || '操作失败，请重试'
  }
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1.5rem;
  background:
    radial-gradient(circle at 25% 18%, rgba(198, 138, 60, 0.18), transparent 26%),
    rgba(26, 20, 16, 0.52);
  backdrop-filter: blur(10px);
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.auth-modal {
  position: relative;
  width: min(440px, 100%);
  display: block;
  overflow: hidden;
  border-radius: 16px;
  border: 1px solid rgba(143, 117, 87, 0.18);
  background: rgba(255, 252, 248, 0.96);
  box-shadow: 0 28px 80px rgba(31, 25, 20, 0.34);
  animation: slideUp 0.25s ease;
}

@keyframes slideUp {
  from { transform: translateY(18px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.close-btn {
  position: absolute;
  top: 1rem;
  right: 1rem;
  z-index: 3;
  width: 34px;
  height: 34px;
  border: 1px solid rgba(143, 117, 87, 0.14);
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.76);
  color: #4f4338;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.close-btn:hover {
  background: #1e1813;
  color: #fff7ef;
}

.auth-visual {
  position: absolute;
  inset: 0;
  display: block;
  padding: 0;
  background:
    linear-gradient(150deg, rgba(247, 239, 220, 0.98), rgba(229, 205, 168, 0.72)),
    url('../assets/images/bgc2.jpg') center/cover;
  opacity: 0.24;
  pointer-events: none;
}

.auth-visual::after {
  content: '';
  position: absolute;
  inset: 0;
  background: rgba(255, 251, 246, 0.5);
}

.auth-panel {
  position: relative;
  z-index: 1;
  width: 100%;
  box-sizing: border-box;
  padding: 3.25rem 2rem 2rem;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 1.2rem;
  background: linear-gradient(180deg, rgba(255, 252, 248, 0.9), rgba(255, 252, 248, 0.78));
}

.auth-heading {
  display: grid;
  gap: 0.35rem;
}

.auth-kicker {
  margin: 0;
  color: #9a7651;
  font-size: 0.78rem;
  letter-spacing: 0;
  text-transform: uppercase;
}

.auth-heading h2 {
  margin: 0;
  color: #1f1914;
  font-family: 'Noto Serif SC', serif;
  font-size: 1.8rem;
  font-weight: 700;
  line-height: 1.25;
  white-space: nowrap;
}

.auth-heading p {
  margin: 0;
  color: #6f6154;
  font-size: 0.92rem;
  line-height: 1.6;
}

.modal-tabs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  padding: 0.25rem;
  border-radius: 10px;
  background: rgba(143, 117, 87, 0.1);
}

.tab-btn {
  height: 38px;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: #5c5045;
  cursor: pointer;
  font-weight: 600;
}

.tab-btn.active {
  background: rgba(255, 255, 255, 0.9);
  color: #1f1914;
  box-shadow: 0 6px 16px rgba(82, 62, 40, 0.1);
}

.auth-form {
  display: grid;
  gap: 0.85rem;
}

.form-field {
  display: grid;
  gap: 0.4rem;
}

.form-field span {
  color: #5c5045;
  font-size: 0.86rem;
  font-weight: 600;
}

.form-field input {
  width: 100%;
  box-sizing: border-box;
  height: 44px;
  border: 1px solid rgba(143, 117, 87, 0.16);
  border-radius: 8px;
  padding: 0 0.85rem;
  background: rgba(255, 255, 255, 0.82);
  color: #241c16;
  font-size: 0.95rem;
}

.form-field input:focus {
  outline: none;
  border-color: rgba(198, 138, 60, 0.66);
  box-shadow: 0 0 0 3px rgba(198, 138, 60, 0.12);
}

.error-msg {
  padding: 0.72rem 0.85rem;
  border-radius: 8px;
  border: 1px solid rgba(185, 70, 54, 0.22);
  background: rgba(185, 70, 54, 0.08);
  color: #9f3a30;
  font-size: 0.86rem;
}

.submit-btn {
  height: 46px;
  border: 0;
  border-radius: 8px;
  background: #1e1813;
  color: #fff7ef;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  font-size: 0.96rem;
  font-weight: 700;
  cursor: pointer;
}

.submit-btn:hover:not(:disabled) {
  background: #3f3329;
}

.submit-btn:disabled {
  opacity: 0.62;
  cursor: not-allowed;
}

.loading-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@media (max-width: 720px) {
  .auth-modal {
    width: min(420px, calc(100vw - 2rem));
  }

  .auth-heading h2 {
    font-size: 1.55rem;
  }

  .auth-panel {
    padding: 3rem 1.35rem 1.35rem;
  }
}
</style>
