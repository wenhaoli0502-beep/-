<template>
  <div class="resources-shell">
    <div class="resources-overlay" />

    <AppNavbar />

    <main class="resources-main">
      <section class="hero-copy">
        <p class="hero-kicker">资源库</p>
        <h1 class="hero-title">学习资料、提示词参考与创作研究</h1>
        <p class="hero-subtitle">汇集诗词解读、提示词写法、模型理解与社区讨论，方便你在创作前快速查阅</p>
      </section>

      <section class="stats-overview">
        <div class="stat-card" v-for="s in overviewStats" :key="s.label">
          <div class="stat-icon" v-html="s.icon"></div>
          <div class="stat-info"><strong>{{ s.value }}</strong><span>{{ s.label }}</span></div>
        </div>
      </section>

      <section class="category-nav">
        <div class="category-grid">
          <div v-for="cat in categoryList" :key="cat.id" class="category-item" :class="{ active: selectedCategory === cat.name }" @click="selectedCategory = cat.name">
            <span class="category-icon" v-html="cat.icon"></span>
            <div class="category-info"><strong>{{ cat.name }}</strong><span>{{ cat.count }} 个资源</span></div>
          </div>
        </div>
      </section>

      <section class="filter-bar">
        <div class="search-row">
          <div class="search-box">
            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><path d="m21 21-4.35-4.35"></path></svg>
            <input v-model="searchQuery" type="text" placeholder="搜索资源标题、内容或标签..." class="search-input" />
          </div>
          <select v-model="sortBy" class="filter-select">
            <option value="newest">最新发布</option>
            <option value="popular">最受欢迎</option>
            <option value="downloads">下载最多</option>
          </select>
          <select v-model="filterLevel" class="filter-select">
            <option value="">所有级别</option>
            <option value="入门">入门</option>
            <option value="进阶">进阶</option>
            <option value="高级">高级</option>
          </select>
        </div>
        <div class="tags-row">
          <span class="tags-label">热门标签：</span>
          <button v-for="tag in hotTags" :key="tag" class="tag-btn" :class="{ active: selectedTags.includes(tag) }" @click="toggleTag(tag)">{{ tag }}</button>
        </div>
      </section>

      <div class="result-summary">
        <span>{{ filteredResources.length }} 个资源</span>
        <button v-if="selectedCategory !== '全部' || selectedTags.length || filterLevel || searchQuery" class="clear-btn" @click="resetFilters">清除筛选</button>
      </div>

      <section v-if="filteredResources.length" class="resource-grid">
        <article v-for="r in filteredResources" :key="r.id" class="resource-card" @click="openDetail(r)">
          <div class="card-visual" :style="{ background: r.background }">
            <span class="category-badge">{{ r.category }}</span>
            <span class="card-icon" v-html="r.icon"></span>
            <button class="fav-btn" :class="{ active: r.favorited }" @click.stop="toggleFavorite(r)">
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" :fill="r.favorited ? 'currentColor' : 'none'" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg>
            </button>
          </div>
          <div class="card-body">
            <div class="card-header">
              <h2 class="resource-title">{{ r.title }}</h2>
              <span class="level-badge" :class="r.level">{{ r.level }}</span>
            </div>
            <p class="resource-desc">{{ r.description }}</p>
            <div class="resource-tags">
              <span v-for="tag in r.tags.slice(0, 3)" :key="tag" class="resource-tag">{{ tag }}</span>
            </div>
            <div class="card-footer">
              <div class="resource-stats">
                <span class="stat"><svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg> {{ r.downloads }}</span>
                <span class="stat"><svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg> {{ r.favorites }}</span>
              </div>
              <span class="date-text">{{ r.date }}</span>
            </div>
          </div>
        </article>
      </section>

      <section v-else class="empty-state">
        <h2>没有匹配的资源</h2>
        <p>换个关键词或清除筛选条件试试</p>
      </section>
    </main>

    <Teleport to="body">
      <Transition name="modal-fade">
        <div v-if="detailResource" class="detail-overlay" @click="closeDetail">
          <div class="detail-modal" @click.stop>
            <button class="detail-close" @click="closeDetail">
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
            </button>
            <div class="detail-header" :style="{ background: detailResource.background }">
              <div class="header-content">
                <span class="detail-category">{{ detailResource.category }}</span>
                <h1 class="detail-title">{{ detailResource.title }}</h1>
                <div class="detail-meta-row">
                  <span class="level-badge" :class="detailResource.level">{{ detailResource.level }}</span>
                  <span>{{ detailResource.date }}</span>
                </div>
              </div>
            </div>
            <div class="detail-body">
              <p class="detail-description">{{ detailResource.fullDescription || detailResource.description }}</p>
              <div class="detail-tags"><span v-for="tag in detailResource.tags" :key="tag" class="detail-tag">{{ tag }}</span></div>
              <div v-if="detailResource.content" class="content-preview">
                <h3>内容预览</h3>
                <pre>{{ detailResource.content }}</pre>
              </div>
              <div class="detail-actions">
                <button class="action-btn primary" @click="downloadResource(detailResource)">
                  <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
                  下载资源
                </button>
                <button class="action-btn secondary" :class="{ active: detailResource.favorited }" @click="toggleFavorite(detailResource)">
                  <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" :fill="detailResource.favorited ? 'currentColor' : 'none'" stroke="currentColor" stroke-width="2"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg>
                  {{ detailResource.favorited ? '已收藏' : '收藏' }}
                </button>
                <button class="action-btn secondary" @click="shareResource(detailResource)">
                  <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="18" cy="5" r="3"></circle><circle cx="6" cy="12" r="3"></circle><circle cx="18" cy="19" r="3"></circle><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"></line><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"></line></svg>
                  分享
                </button>
              </div>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import AppNavbar from '../components/AppNavbar.vue'
import { resourcesApi } from '../api'

const CAT_ICONS = {
  '全部': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>',
  '提示词写法': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"/></svg>',
  '诗词解读': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>',
  '模型理解': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="8" width="18" height="12" rx="2"/><path d="M12 8V4"/><circle cx="8" cy="13" r="1"/><circle cx="16" cy="13" r="1"/></svg>',
  '工具推荐': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>',
  '社区讨论': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
}

const resources = ref([])

const categoryList = computed(() => {
  const names = ['全部', '提示词写法', '诗词解读', '模型理解', '工具推荐', '社区讨论']
  return names.map((name, i) => ({
    id: i + 1,
    name,
    icon: CAT_ICONS[name] ?? CAT_ICONS['全部'],
    count: name === '全部' ? resources.value.length : resources.value.filter(r => r.category === name).length
  }))
})

const hotTags = ['水墨风', '提示词', '李白', '山水', '情感', '构图', '色彩']
const selectedTags = ref([])
const searchQuery = ref('')
const selectedCategory = ref('全部')
const sortBy = ref('newest')
const filterLevel = ref('')

const overviewStats = computed(() => [
  { icon: '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>', value: resources.value.length, label: '总资源数' },
  { icon: '<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>', value: resources.value.reduce((s, r) => s + r.downloads, 0), label: '总下载量' },
  { icon: '<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>', value: resources.value.reduce((s, r) => s + r.favorites, 0), label: '收藏次数' },
  { icon: '<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M23 4v6h-6"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>', value: resources.value.filter(r => { const d = new Date(r.created_at ?? r.date); const w = new Date(); w.setDate(w.getDate() - 30); return d > w; }).length, label: '本月新增' }
])

const filteredResources = computed(() => {
  let result = resources.value
  if (selectedCategory.value !== '全部') result = result.filter(r => r.category === selectedCategory.value)
  if (searchQuery.value) { const q = searchQuery.value.toLowerCase(); result = result.filter(r => r.title.toLowerCase().includes(q) || r.description.toLowerCase().includes(q) || r.tags.some(t => t.toLowerCase().includes(q))) }
  if (filterLevel.value) result = result.filter(r => r.level === filterLevel.value)
  if (selectedTags.value.length) result = result.filter(r => selectedTags.value.some(t => r.tags.includes(t)))
  if (sortBy.value === 'newest') result = [...result].sort((a, b) => new Date(b.created_at ?? b.date) - new Date(a.created_at ?? a.date))
  else if (sortBy.value === 'popular') result = [...result].sort((a, b) => b.favorites - a.favorites)
  else if (sortBy.value === 'downloads') result = [...result].sort((a, b) => b.downloads - a.downloads)
  return result
})

const detailResource = ref(null)

const toggleTag = (tag) => { const i = selectedTags.value.indexOf(tag); i > -1 ? selectedTags.value.splice(i, 1) : selectedTags.value.push(tag) }
const toggleFavorite = (r) => { r.favorited = !r.favorited; r.favorites += r.favorited ? 1 : -1 }
const openDetail = (r) => { detailResource.value = r; document.body.style.overflow = 'hidden' }
const closeDetail = () => { detailResource.value = null; document.body.style.overflow = '' }

const downloadResource = (r) => {
  r.downloads++
  const blob = new Blob([r.content || r.description], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url; a.download = `${r.title}.txt`; a.click()
  URL.revokeObjectURL(url)
}

const shareResource = async (r) => {
  const text = `${r.title}\n\n${r.description}\n\n来自 AI Poetry Painting 资源库`
  if (navigator.share) {
    try { await navigator.share({ title: r.title, text }) } catch {}
  } else {
    await navigator.clipboard.writeText(text)
    window.$toast?.success('已复制分享内容到剪贴板')
  }
}

const resetFilters = () => { searchQuery.value = ''; selectedCategory.value = '全部'; selectedTags.value = []; filterLevel.value = ''; sortBy.value = 'newest' }

onMounted(async () => {
  try {
    resources.value = await resourcesApi.getResources()
  } catch (e) {
    console.warn('[Resources] 加载资源失败，使用空列表', e)
  }

  gsap.timeline({ defaults: { ease: 'power3.out', duration: 0.7 } })
    .fromTo('.hero-copy', { y: 28, opacity: 0 }, { y: 0, opacity: 1 })
    .fromTo('.stats-overview', { y: 24, opacity: 0 }, { y: 0, opacity: 1 }, '-=0.35')
    .fromTo('.category-nav', { y: 24, opacity: 0 }, { y: 0, opacity: 1 }, '-=0.35')
    .fromTo('.filter-bar', { y: 24, opacity: 0 }, { y: 0, opacity: 1 }, '-=0.35')
    .fromTo('.resource-card', { y: 30, opacity: 0 }, { y: 0, opacity: 1, stagger: 0.08 }, '-=0.35')
})
</script>

<style scoped>
.resources-shell { min-height: 100vh; min-height: 100dvh; position: relative; overflow-x: hidden; }
.resources-overlay { position: fixed; inset: 0; background: linear-gradient(180deg, rgba(255,251,246,0.18), rgba(255,251,246,0.4)), radial-gradient(circle at 18% 18%, rgba(205,150,86,0.15), transparent 20%); pointer-events: none; z-index: 0; }
.resources-main { position: relative; z-index: 1; width: min(1400px, calc(100% - 2rem)); margin: 0 auto; padding: 7rem 0 4rem; }

.hero-copy { text-align: center; margin-bottom: 2.5rem; }
.hero-kicker { font-size: 0.8rem; color: #9a7651; text-transform: uppercase; letter-spacing: 0.25em; margin-bottom: 0.5rem; }
.hero-title { font-size: 2.4rem; color: #1f1914; margin-bottom: 0.75rem; font-weight: 700; font-family: 'Noto Serif SC', serif; }
.hero-subtitle { font-size: 1rem; color: #5b534b; max-width: 600px; margin: 0 auto; line-height: 1.7; }

.stats-overview { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; margin-bottom: 2rem; }
.stat-card { display: flex; align-items: center; gap: 1rem; padding: 1.25rem; background: rgba(255,252,248,0.82); border-radius: 16px; border: 1px solid rgba(180,140,100,0.1); backdrop-filter: blur(12px); transition: all 0.3s ease; box-shadow: 0 4px 20px rgba(82,62,40,0.03); }
.stat-card:hover { transform: translateY(-4px); box-shadow: 0 12px 32px rgba(82,62,40,0.08); }
.stat-icon { display: flex; align-items: center; justify-content: center; }
.stat-icon :deep(svg) { display: block; }
.stat-info strong { font-size: 1.4rem; color: #1f1914; display: block; }
.stat-info span { font-size: 0.85rem; color: #8b7a68; }

.category-nav { margin-bottom: 1.5rem; }
.category-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 0.75rem; }
.category-item { display: flex; align-items: center; gap: 0.75rem; padding: 1rem 1.25rem; background: rgba(255,252,248,0.82); border-radius: 14px; border: 2px solid transparent; cursor: pointer; transition: all 0.3s ease; backdrop-filter: blur(10px); box-shadow: 0 2px 12px rgba(82,62,40,0.03); }
.category-item:hover { border-color: rgba(180,140,100,0.25); transform: translateY(-2px); box-shadow: 0 8px 24px rgba(82,62,40,0.06); }
.category-item.active { border-color: #c68a3c; background: linear-gradient(135deg, rgba(201,166,122,0.15), rgba(166,128,88,0.08)); box-shadow: 0 4px 16px rgba(166,128,88,0.08); }
.category-icon { display: flex; align-items: center; justify-content: center; }
.category-icon :deep(svg) { display: block; }
.category-info strong { display: block; font-size: 1rem; color: #1f1914; }
.category-info span { font-size: 0.8rem; color: #8b7a68; }

.filter-bar { background: rgba(255,252,248,0.82); border-radius: 18px; padding: 1.5rem; margin-bottom: 1rem; border: 1px solid rgba(180,140,100,0.1); backdrop-filter: blur(14px); box-shadow: 0 4px 20px rgba(82,62,40,0.03); }
.search-row { display: flex; flex-wrap: wrap; gap: 0.75rem; align-items: flex-end; margin-bottom: 1rem; }
.search-box { display: flex; align-items: center; gap: 0.75rem; flex: 1; min-width: 260px; padding: 0.7rem 1rem; background: rgba(255,255,255,0.75); border: 1px solid rgba(180,140,100,0.18); border-radius: 12px; transition: border-color 0.25s ease; }
.search-box:focus-within { border-color: #c68a3c; }
.search-box svg { color: #8b7a68; flex-shrink: 0; }
.search-input { flex: 1; border: none; background: transparent; font-size: 0.95rem; color: #4a3f35; outline: none; }
.search-input::placeholder { color: #a89888; }
.filter-select { padding: 0.65rem 1rem; border: 1px solid rgba(180,140,100,0.2); border-radius: 12px; background: rgba(255,255,255,0.8); font-size: 0.9rem; color: #4a3f35; cursor: pointer; outline: none; transition: all 0.25s; }
.filter-select:focus { border-color: #c68a3c; }
.tags-row { display: flex; align-items: center; gap: 0.75rem; flex-wrap: wrap; }
.tags-label { font-size: 0.85rem; color: #6b5a48; font-weight: 500; }
.tag-btn { padding: 0.4rem 0.85rem; background: rgba(180,140,100,0.08); border: 1px solid rgba(180,140,100,0.18); border-radius: 20px; font-size: 0.85rem; color: #6b5a48; cursor: pointer; transition: all 0.25s ease; }
.tag-btn:hover { background: rgba(180,140,100,0.18); transform: translateY(-1px); }
.tag-btn.active { background: linear-gradient(135deg, #c68a3c, #b57d35); color: #fff; border-color: transparent; }
.result-summary { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; color: #8b7a68; font-size: 0.9rem; }
.clear-btn { padding: 0.4rem 0.85rem; background: transparent; border: 1px solid rgba(180,140,100,0.25); border-radius: 10px; color: #8b6c52; font-size: 0.85rem; cursor: pointer; transition: all 0.25s; }
.clear-btn:hover { background: rgba(180,140,100,0.1); border-color: #c68a3c; }

.resource-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 1.5rem; }
.resource-card { background: rgba(255,252,248,0.88); border-radius: 18px; overflow: hidden; border: 1px solid rgba(180,140,100,0.1); cursor: pointer; transition: all 0.35s cubic-bezier(0.4,0,0.2,1); box-shadow: 0 4px 20px rgba(82,62,40,0.04); }
.resource-card:hover { transform: translateY(-6px); box-shadow: 0 16px 40px rgba(82,62,40,0.1); }
.card-visual { position: relative; height: 150px; display: flex; align-items: flex-end; justify-content: space-between; padding: 1rem; }
.category-badge { padding: 0.3rem 0.65rem; background: rgba(255,255,255,0.9); border-radius: 15px; font-size: 0.75rem; color: #6b5a48; }
.card-icon { display: flex; align-items: center; justify-content: center; }
.card-icon :deep(svg) { display: block; }
.fav-btn { position: absolute; top: 1rem; right: 1rem; width: 34px; height: 34px; display: flex; align-items: center; justify-content: center; background: rgba(255,255,255,0.85); border: none; border-radius: 50%; cursor: pointer; transition: all 0.2s; color: #8b7a68; }
.fav-btn:hover { transform: scale(1.1); }
.fav-btn.active { color: #e74c3c; }
.card-body { padding: 1.25rem; }
.card-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 0.75rem; margin-bottom: 0.75rem; }
.resource-title { font-size: 1.1rem; color: #1f1914; font-weight: 700; line-height: 1.4; flex: 1; }
.level-badge { padding: 0.2rem 0.6rem; border-radius: 12px; font-size: 0.72rem; font-weight: 500; flex-shrink: 0; }
.level-badge.入门 { background: rgba(76,175,80,0.15); color: #2e7d32; }
.level-badge.进阶 { background: rgba(255,152,0,0.15); color: #ef6c00; }
.level-badge.高级 { background: rgba(244,67,54,0.15); color: #c62828; }
.resource-desc { font-size: 0.9rem; color: #6b5a48; line-height: 1.6; margin-bottom: 0.75rem; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.resource-tags { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 0.75rem; }
.resource-tag { padding: 0.25rem 0.6rem; background: rgba(198,138,60,0.1); border-radius: 12px; font-size: 0.75rem; color: #8b6c52; font-weight: 500; }
.card-footer { display: flex; justify-content: space-between; align-items: center; padding-top: 0.75rem; border-top: 1px solid rgba(180,140,100,0.1); }
.resource-stats { display: flex; gap: 1rem; }
.resource-stats .stat { display: flex; align-items: center; gap: 0.35rem; font-size: 0.8rem; color: #8b7a68; }
.date-text { font-size: 0.8rem; color: #8b7a68; }

.empty-state { text-align: center; padding: 5rem 2rem; background: rgba(255,252,248,0.82); border-radius: 20px; border: 1px solid rgba(180,140,100,0.1); box-shadow: 0 4px 24px rgba(82,62,40,0.04); }
.empty-state h2 { font-size: 1.4rem; color: #1f1914; margin-bottom: 0.5rem; font-family: 'Noto Serif SC', serif; }
.empty-state p { font-size: 0.95rem; color: #6b5a48; }

.detail-overlay { position: fixed; inset: 0; z-index: 1000; background: rgba(17,15,14,0.85); backdrop-filter: blur(8px); display: flex; align-items: center; justify-content: center; padding: 2rem; }
.detail-modal { max-width: 720px; width: 100%; max-height: 90vh; background: rgba(255,252,248,0.98); border-radius: 24px; overflow: hidden; box-shadow: 0 25px 60px rgba(0,0,0,0.35); }
.detail-close { position: absolute; top: 1rem; right: 1rem; z-index: 10; width: 36px; height: 36px; display: flex; align-items: center; justify-content: center; background: rgba(255,255,255,0.9); border: none; border-radius: 50%; cursor: pointer; transition: all 0.2s; color: #4a3f35; }
.detail-close:hover { background: #fff; transform: scale(1.1); }
.detail-header { position: relative; height: 180px; padding: 2rem; display: flex; align-items: flex-end; background-size: cover; }
.detail-header::after { content: ''; position: absolute; inset: 0; background: linear-gradient(180deg, transparent 20%, rgba(0,0,0,0.7)); }
.header-content { position: relative; z-index: 1; color: #fff; }
.detail-category { display: inline-block; padding: 0.3rem 0.75rem; background: rgba(255,255,255,0.2); border-radius: 15px; font-size: 0.8rem; margin-bottom: 0.75rem; }
.detail-title { font-size: 1.7rem; font-weight: 700; margin-bottom: 0.5rem; }
.detail-meta-row { display: flex; gap: 1rem; align-items: center; font-size: 0.85rem; opacity: 0.9; }
.detail-body { padding: 1.5rem 2rem 2rem; overflow-y: auto; max-height: calc(90vh - 180px); }
.detail-description { font-size: 0.95rem; color: #5d5147; line-height: 1.8; margin-bottom: 1.25rem; }
.detail-tags { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 1.25rem; }
.detail-tag { padding: 0.4rem 0.85rem; background: rgba(180,140,100,0.12); border-radius: 15px; font-size: 0.85rem; color: #8b6c52; }
.content-preview { margin-bottom: 1.25rem; }
.content-preview h3 { font-size: 1rem; color: #1f1914; margin-bottom: 0.75rem; }
.content-preview pre { background: rgba(180,140,100,0.08); border-radius: 12px; padding: 1.25rem; font-family: 'Courier New', monospace; font-size: 0.9rem; color: #4a3f35; line-height: 1.7; white-space: pre-wrap; margin: 0; }
.detail-actions { display: flex; gap: 0.75rem; flex-wrap: wrap; }
.detail-actions .action-btn { flex: 1; min-width: 120px; height: 48px; border-radius: 12px; border: none; font-size: 0.9rem; font-weight: 600; cursor: pointer; display: flex; align-items: center; justify-content: center; gap: 0.5rem; transition: all 0.25s ease; }
.detail-actions .action-btn.primary { background: linear-gradient(135deg, #c68a3c, #b57d35); color: #fff; }
.detail-actions .action-btn.primary:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(198,138,60,0.4); }
.detail-actions .action-btn.secondary { background: rgba(180,140,100,0.1); color: #6b5a48; border: 1px solid rgba(180,140,100,0.25); }
.detail-actions .action-btn.secondary:hover { background: rgba(180,140,100,0.2); }
.detail-actions .action-btn.secondary.active { background: rgba(231,76,60,0.12); color: #e74c3c; border-color: rgba(231,76,60,0.25); }

.modal-fade-enter-active { animation: fadeIn 0.3s ease; }
.modal-fade-leave-active { animation: fadeIn 0.3s ease reverse; }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

@media (max-width: 768px) {
  .hero-title { font-size: 1.75rem; }
  .stats-overview { grid-template-columns: repeat(2, 1fr); }
  .category-grid { grid-template-columns: repeat(2, 1fr); }
  .resource-grid { grid-template-columns: 1fr; }
  .search-row { flex-direction: column; }
  .search-box { min-width: 100%; }
  .filter-select { width: 100%; }
  .detail-actions { flex-direction: column; }
  .detail-actions .action-btn { width: 100%; }
}
</style>
