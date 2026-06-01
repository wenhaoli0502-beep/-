<template>
  <div class="app-container">
    <BgVideo />
    <router-view v-slot="{ Component }">
      <transition name="page-fade" mode="out-in">
        <component :is="Component" v-if="Component" />
      </transition>
    </router-view>
    <ToastContainer ref="toastRef" />
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useUserStore } from './stores/user'
import ToastContainer from './components/ToastContainer.vue'
import BgVideo from './components/BgVideo.vue'

const { checkAuth } = useUserStore()
const toastRef = ref(null)

onMounted(() => {
  checkAuth()
})
</script>

<style>
/* 页面过渡动画 */
.page-fade-enter-active,
.page-fade-leave-active {
  transition: opacity var(--transition-slow), transform var(--transition-slow);
}

.page-fade-enter-from {
  opacity: 0;
  transform: translateY(8px);
}

.page-fade-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}
</style>

<style scoped>
.app-container {
  width: 100%;
  min-height: 100vh;
}
</style>
