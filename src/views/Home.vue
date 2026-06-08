<template>
  <div class="home-shell" id="home-container">
    <div class="home-overlay" />

    <AppNavbar />

    <main class="hero-main">
      <section class="hero-copy">
        <h1 class="hero-title">AI Poetry Painting</h1>
        <p class="hero-subtitle">
          Start with a poem, a scene, or an emotion, and let AI help you visualize it before refining it in the studio
        </p>
      </section>

      <section class="entry-card">
        <div class="input-container">
          <input type="text" v-model="homePrompt" class="chat-input" aria-label="输入诗句或画面描述"
            placeholder="输入一句古诗、一段意境，或你想要的画面方向，让ta陪你把画面聊出来…" @keydown.enter.exact.prevent="goToStudio" />
          <button class="send-btn" @click="goToStudio">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M22 2L11 13"></path>
              <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
            </svg>
          </button>
        </div>
      </section>

      <div class="scroll-indicator">
        <p class="scroll-text">向下滑动查看更多</p>
        <div class="scroll-arrow">
          <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="6 9 12 15 18 9"></polyline>
          </svg>
        </div>
      </div>
    </main>

    <section class="featured-gallery">
      <div class="gallery-container">
        <h2 class="gallery-title">精选诗画</h2>
        <div class="gallery-grid">
          <div class="gallery-card" v-for="poem in featuredPoems" :key="poem.text" @click="goToStudioWithPoem(poem.text)">
            <div class="card-image">
              <img :src="poem.image" :alt="poem.text" />
            </div>
            <div class="card-content">
              <p class="poem-text">「{{ poem.text }}」</p>
              <p class="author-text">—— {{ poem.author }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { gsap } from 'gsap'
import AppNavbar from '../components/AppNavbar.vue'

const router = useRouter()
const homePrompt = ref('')

const featuredPoems = ref([
  { text: '明月松间照，清泉石上流', author: '王维', image: new URL('../assets/images/bgc1.jpg', import.meta.url).href },
  { text: '春江潮水连海平，海上明月共潮生', author: '张若虚', image: new URL('../assets/images/bgc2.jpg', import.meta.url).href },
  { text: '接天莲叶无穷碧，映日荷花别样红', author: '杨万里', image: new URL('../assets/images/bgc3.jpg', import.meta.url).href },
  { text: '大漠孤烟直，长河落日圆', author: '王维', image: new URL('../assets/images/bgc4.jpg', import.meta.url).href },
])

const goToStudio = () => {
  router.push({ path: '/studio', query: { prompt: homePrompt.value.trim() || '床前月色清冷，空气安静，带着淡淡思乡之情。' } })
}

const goToStudioWithPoem = (poem) => {
  router.push({ path: '/studio', query: { prompt: poem } })
}

onMounted(() => {
  // 注意：不要对 .page-nav 做入场动画 —— 它是 App 级常驻组件，
  // 切换路由时会被 yank 到 opacity:0 然后再渐入，造成 navbar 闪烁
  gsap
    .timeline({ defaults: { ease: 'power3.out', duration: 0.7 } })
    .fromTo('.hero-copy', { y: 28, opacity: 0 }, { y: 0, opacity: 1 })
    .fromTo('.entry-card', { y: 30, opacity: 0 }, { y: 0, opacity: 1 }, '-=0.35')
    .fromTo('.scroll-indicator', { y: 30, opacity: 0 }, { y: 0, opacity: 1 }, '-=0.25')
})
</script>

<style scoped>
#home-container,
.home-shell {
  min-height: 100vh;
  position: relative;
  overflow-x: hidden;
}

.home-overlay {
  position: fixed;
  inset: 0;
  z-index: 0;
  background:
    linear-gradient(180deg, rgba(255, 251, 246, 0.18), rgba(255, 251, 246, 0.4)),
    radial-gradient(circle at 18% 18%, rgba(205, 150, 86, 0.18), transparent 20%);
  pointer-events: none;
}

.hero-main {
  position: relative;
  z-index: 1;
  width: min(1080px, calc(100% - 2rem));
  margin: 0 auto;
  padding: 5.7rem 0 3.3rem;
  min-height: 100vh;
  box-sizing: border-box;
  display: grid;
  gap: 1rem;
}

.hero-copy {
  display: grid;
  gap: 1.35rem;
  justify-items: center;
  text-align: center;
  max-width: 860px;
  margin: 140px auto 2rem;
}

.hero-title {
  margin: 0;
  font-size: clamp(3rem, 7vw, 5.3rem);
  line-height: 0.98;
  color: var(--color-text-primary);
  font-family: var(--font-serif);
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.8);
}

.hero-subtitle {
  max-width: 700px;
  margin: 0;
  font-size: 1rem;
  line-height: 1.9;
  color: #453b32;
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.8);
}

.entry-card {
  width: min(100%, 820px);
  margin: 0 auto;
  background: transparent;
  border-radius: 0;
  padding: 0;
  border: none;
  box-shadow: none;
}

.input-container {
  position: relative;
  width: 70%;
  margin: 0 auto;
}

.chat-input {
  width: 100%;
  height: 40px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(120, 103, 84, 0.2);
  border-radius: 8px;
  outline: none;
  font-size: 0.98rem;
  color: #1c1917;
  padding: 0 2.5rem 0 1rem;
  line-height: 1.7;
  transition: all 0.3s ease;
  display: block;
}

.chat-input:focus {
  border-color: var(--border-color-focus);
  box-shadow: 0 0 0 2px var(--color-primary-light);
}

.send-btn {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  background: transparent;
  border: none;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-text-tertiary);
  cursor: pointer;
  transition: all var(--transition-smooth);
}

.send-btn:hover {
  transform: translateY(-50%) scale(1.1);
  color: var(--color-text-primary);
}

.send-btn svg {
  width: 18px;
  height: 18px;
}

.scroll-indicator {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  color: #5c5045;
  z-index: 10;
  margin-top: 10rem;
  padding-bottom: 2rem;
}

.scroll-text {
  margin: 0;
  font-size: 0.85rem;
  font-weight: 500;
  letter-spacing: 0.05em;
}

.scroll-arrow {
  font-size: 1.2rem;
  animation: bounce 2s infinite;
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
  40% { transform: translateY(8px); }
  60% { transform: translateY(4px); }
}

.featured-gallery {
  padding: 5rem 0;
}

.gallery-container {
  width: min(1080px, calc(100% - 2rem));
  margin: 0 auto;
}

.gallery-title {
  text-align: center;
  font-size: 2.2rem;
  font-weight: 600;
  color: var(--color-text-tertiary);
  margin-bottom: var(--space-3xl);
  font-family: var(--font-serif);
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.8);
}

.gallery-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-2xl);
}

.gallery-card {
  background: var(--bg-glass);
  border-radius: var(--radius-5xl);
  overflow: hidden;
  box-shadow: 0 12px 30px rgba(60, 44, 29, 0.05);
  transition: all var(--transition-smooth);
  cursor: pointer;
  border: 1px solid rgba(146, 119, 88, 0.07);
  backdrop-filter: blur(8px);
}

.gallery-card:hover {
  transform: translateY(-8px);
  box-shadow: var(--shadow-lg);
}

.card-image {
  height: 240px;
  overflow: hidden;
}

.card-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s ease;
}

.gallery-card:hover .card-image img {
  transform: scale(1.05);
}

.card-content {
  padding: 1.5rem;
  text-align: center;
}

.poem-text {
  margin: 0 0 0.5rem;
  font-size: 1.1rem;
  font-weight: 500;
  color: var(--color-text-primary);
  font-family: var(--font-serif);
  line-height: 1.5;
}

.author-text {
  margin: 0;
  font-size: 0.9rem;
  color: var(--color-text-muted);
}

@media (max-width: 768px) {
  .hero-main {
    width: min(100%, calc(100% - 1rem));
    padding: 5.8rem 0 2.6rem;
  }

  .entry-card {
    border-radius: 24px;
  }

  .featured-gallery {
    padding: 3rem 0;
  }

  .gallery-title {
    font-size: 1.8rem;
    margin-bottom: 2rem;
  }

  .gallery-grid {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }

  .card-image {
    height: 200px;
  }

  .poem-text {
    font-size: 1rem;
  }
}
</style>
