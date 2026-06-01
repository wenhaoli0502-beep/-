<template>
  <div class="auth-nav-button" ref="menuRef">
    <button class="avatar-button" type="button" :title="buttonTitle" @click="handleAvatarClick">
      <img v-if="isAuthenticated && user?.avatar" :src="user.avatar" alt="用户头像" class="avatar-image" />
      <span v-else-if="isAuthenticated" class="avatar-fallback">{{ userInitial }}</span>
      <svg v-else xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M20 21a8 8 0 0 0-16 0"></path>
        <circle cx="12" cy="7" r="4"></circle>
      </svg>
    </button>

    <div v-if="menuOpen && isAuthenticated" class="user-menu">
      <div class="user-summary">
        <strong>{{ user?.username }}</strong>
        <span>{{ user?.email }}</span>
      </div>
      <label class="menu-item upload-item">
        上传头像
        <input type="file" accept="image/*" @change="handleAvatarUpload" />
      </label>
      <router-link class="menu-item" to="/history" @click="menuOpen = false">我的历史</router-link>
      <button class="menu-item danger" type="button" @click="handleLogout">退出登录</button>
    </div>

    <AuthModal :show="showAuthModal" @close="showAuthModal = false" @success="showAuthModal = false" />
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import AuthModal from './AuthModal.vue'
import { useUserStore } from '../stores/user'
import { compressImage, fileToDataURL, validateImageFile } from '../utils'

const { user, isAuthenticated, logout, updateAvatar } = useUserStore()

const showAuthModal = ref(false)
const menuOpen = ref(false)
const menuRef = ref(null)

const userInitial = computed(() => user.value?.username?.slice(0, 1).toUpperCase() || '我')
const buttonTitle = computed(() => isAuthenticated.value ? '个人中心' : '登录')

const handleAvatarClick = () => {
  if (!isAuthenticated.value) {
    showAuthModal.value = true
    return
  }
  menuOpen.value = !menuOpen.value
}

const handleLogout = () => {
  logout()
  menuOpen.value = false
}

const handleAvatarUpload = async (event) => {
  const file = event.target.files?.[0]
  if (!file) return

  const validation = validateImageFile(file)
  if (!validation.valid) {
    window.$toast?.warning(validation.message)
    event.target.value = ''
    return
  }

  try {
    const dataUrl = await fileToDataURL(file)
    const avatar = await compressImage(dataUrl, {
      maxWidth: 256,
      maxHeight: 256,
      quality: 0.78,
      format: 'image/jpeg'
    })
    await updateAvatar(avatar)
    menuOpen.value = false
  } catch (error) {
    window.$toast?.error(error.message || '头像上传失败，请重试')
  } finally {
    event.target.value = ''
  }
}

const closeOnOutsideClick = (event) => {
  if (!menuRef.value?.contains(event.target)) {
    menuOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', closeOnOutsideClick)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', closeOnOutsideClick)
})
</script>

<style scoped>
.auth-nav-button {
  position: absolute;
  right: 1rem;
  top: 50%;
  transform: translateY(-50%);
  z-index: 2;
}

.avatar-button {
  width: 28px;
  height: 28px;
  border: 1px solid rgba(120, 103, 84, 0.18);
  border-radius: 50%;
  padding: 0;
  background: rgba(255, 255, 255, 0.78);
  color: #42372e;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  overflow: hidden;
  box-shadow: 0 8px 18px rgba(82, 62, 40, 0.12);
}

.avatar-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-fallback {
  font-size: 0.78rem;
  font-weight: 700;
  line-height: 1;
}

.user-menu {
  position: absolute;
  top: calc(100% + 0.65rem);
  right: 0;
  width: 190px;
  padding: 0.5rem;
  border-radius: 10px;
  border: 1px solid rgba(120, 103, 84, 0.16);
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 18px 40px rgba(82, 62, 40, 0.16);
  backdrop-filter: blur(10px);
}

.user-summary {
  padding: 0.55rem 0.6rem 0.65rem;
  border-bottom: 1px solid rgba(120, 103, 84, 0.12);
  margin-bottom: 0.35rem;
}

.user-summary strong,
.user-summary span {
  display: block;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-summary strong {
  color: #1f1914;
  font-size: 0.9rem;
}

.user-summary span {
  margin-top: 0.2rem;
  color: #7a6a5b;
  font-size: 0.76rem;
}

.menu-item {
  width: 100%;
  min-height: 34px;
  border: 0;
  border-radius: 8px;
  padding: 0 0.6rem;
  background: transparent;
  color: #4f4338;
  display: flex;
  align-items: center;
  text-decoration: none;
  font-size: 0.85rem;
  cursor: pointer;
  box-sizing: border-box;
}

.menu-item:hover {
  background: rgba(198, 138, 60, 0.1);
}

.menu-item.danger {
  color: #9f3a30;
}

.upload-item input {
  display: none;
}

@media (max-width: 768px) {
  .auth-nav-button {
    right: 0.65rem;
  }

  .avatar-button {
    width: 26px;
    height: 26px;
  }
}
</style>
