import { h } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'

// 首页作为首屏核心，保持静态导入
import Home from '../views/Home.vue'

// 其他页面启用动态导入（懒加载），大幅提升首屏加载速度
const Studio = () => import('../views/Studio.vue')
const Learning = () => import('../views/Learning.vue')
const Gallery = () => import('../views/Gallery.vue')
const Resources = () => import('../views/Resources.vue')
const History = () => import('../views/History.vue')

const NotFound = {
  render() {
    return h('div', { style: 'text-align:center;padding:8rem 2rem' }, [
      h('h1', { style: 'font-size:3rem;color:#1f1914;font-family:\'Noto Serif SC\',serif' }, '404'),
      h('p', { style: 'color:#7a6a5b;margin:1rem 0' }, '页面未找到'),
      h('a', { href: '/', style: 'color:#c68a3c' }, '返回首页')
    ])
  }
}

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/studio',
    name: 'Studio',
    component: Studio
  },
  {
    path: '/learning',
    name: 'Learning',
    component: Learning
  },
  {
    path: '/gallery',
    name: 'Gallery',
    component: Gallery
  },
  {
    path: '/resources',
    name: 'Resources',
    component: Resources
  },
  {
    path: '/history',
    name: 'History',
    component: History
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: NotFound
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  // 切换路由时自动滚动到顶部，提升体验
  scrollBehavior() {
    return { top: 0 }
  }
})

export default router
