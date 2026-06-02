<template>
  <div class="bg-video-wrapper">
    <!-- 静态降级背景 -->
    <div class="bg-fallback" />
    <!-- 视频：移动端自动降级 -->
    <video
      v-if="!isMobile && !videoFailed"
      class="bg-video"
      autoplay
      loop
      muted
      playsinline
      preload="auto"
      :poster="poster"
      @error="onVideoError"
      ref="videoEl"
    >
      <source :src="videoSrc" type="video/mp4">
    </video>
    <!-- 全局柔光蒙版（原各页 .xxx-overlay 在此统一） -->
    <div class="bg-overlay-tint" />
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed, nextTick } from 'vue'
import defaultVideo from '../assets/images/bgcvideo.mp4'

const props = defineProps({
  src: { type: String, default: '' },
  poster: { type: String, default: '' }
})

const videoSrc = computed(() => {
  if (!props.src || props.src.startsWith('../assets/')) {
    return defaultVideo
  }
  return props.src
})

const isMobile = ref(false)
const videoFailed = ref(false)
const videoEl = ref(null)

function checkMobile() {
  isMobile.value = window.innerWidth < 768 ||
    /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent)
}

function onVideoError() {
  videoFailed.value = true
}

onMounted(async () => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
  await nextTick()
  if (videoEl.value) {
    videoEl.value.play().catch(() => {})
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', checkMobile)
})
</script>

<style scoped>
.bg-video-wrapper {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 0;
  overflow: hidden;
}

.bg-fallback {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, #f5f0e8 0%, #e8e0d5 50%, #d6c8b8 100%);
}

.bg-video {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  opacity: 0.9;
}

.bg-overlay-tint {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(180deg, rgba(255, 251, 246, 0.18), rgba(255, 251, 246, 0.4)),
    radial-gradient(circle at 18% 18%, rgba(205, 150, 86, 0.15), transparent 20%);
  pointer-events: none;
}
</style>
