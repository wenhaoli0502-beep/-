<template>
  <header class="page-header">
    <nav class="page-nav">
      <router-link to="/" class="nav-link" :class="{ active: isActive('/') }">首页</router-link>
      <router-link to="/gallery" class="nav-link" :class="{ active: isActive('/gallery') }">画廊</router-link>
      <router-link to="/learning" class="nav-link" :class="{ active: isActive('/learning') }">学习</router-link>
      <router-link to="/resources" class="nav-link" :class="{ active: isActive('/resources') }">资源</router-link>
      <router-link to="/studio" class="nav-link" :class="{ active: isActive('/studio') }">创作室</router-link>
      <AuthNavButton />
    </nav>
  </header>
</template>

<script setup>
import { useRoute } from 'vue-router'
import AuthNavButton from './AuthNavButton.vue'

const route = useRoute()

const isActive = (path) => {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}
</script>

<style scoped>
.page-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 40;
  padding: 1rem 1.5rem 0.5rem;
  background: transparent;
  pointer-events: none;
}

.page-nav {
  position: relative;
  width: min(100%, 1080px);
  margin: 0 auto;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1.5rem;
  padding: 0.8rem 1.2rem;
  border-radius: 10px;
  border: 1px solid rgba(120, 103, 84, 0.2);
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  box-shadow: 0 18px 45px rgba(82, 62, 40, 0.08);
  pointer-events: auto;
}

.nav-link {
  font-size: 0.95rem;
  font-weight: 500;
  color: #5c5045;
  transition: color 0.3s ease;
  text-decoration: none;
  position: relative;
  padding-bottom: 0.25rem;
  text-shadow: none;
}

.nav-link:hover,
.nav-link.active {
  color: #17110c;
}

.nav-link.active::after {
  content: '';
  position: absolute;
  left: 0;
  bottom: 0;
  width: 100%;
  height: 2px;
  background: linear-gradient(90deg, #c9a67a, #a68058);
  border-radius: 2px;
  z-index: 1;
}

@media (max-width: 768px) {
  .page-header {
    padding: 1rem 1rem 0.5rem;
  }

  .page-nav {
    gap: 0.75rem;
    padding: 0.75rem 1rem;
    flex-wrap: wrap;
  }

  .nav-link {
    font-size: 0.85rem;
  }
}
</style>
