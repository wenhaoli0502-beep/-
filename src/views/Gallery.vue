<template>
  <div class="gallery-shell">
    <div class="gallery-overlay" />

    <AppNavbar />

    <main class="gallery-main">
      <section class="hero-copy">
        <p class="hero-kicker">诗意画廊</p>
        <h1 class="hero-title">AI 古诗词画面展廊</h1>
        <p class="hero-subtitle">浏览不同诗句在水墨、长卷、现代拼贴与氛围化表达中的视觉转译</p>
      </section>

      <section class="filter-section">
        <div class="filter-row">
          <div class="search-box">
            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>
            </svg>
            <input v-model="searchQuery" type="text" placeholder="搜索诗词标题或内容..." class="search-input" @input="onSearchChange" />
          </div>
          <label class="filter-item">
            <span class="filter-label">作者</span>
            <select v-model="selectedAuthor" class="filter-select" @change="loadPoems">
              <option value="">全部作者</option>
              <option v-for="author in authors" :key="author" :value="author">{{ author }}</option>
            </select>
          </label>
          <label class="filter-item">
            <span class="filter-label">风格</span>
            <select v-model="selectedStyle" class="filter-select" @change="loadPoems">
              <option value="">全部风格</option>
              <option v-for="style in styles" :key="style.value" :value="style.value">{{ style.label }}</option>
            </select>
          </label>
          <label class="filter-item">
            <span class="filter-label">情感</span>
            <select v-model="selectedMood" class="filter-select" @change="loadPoems">
              <option value="">全部情感</option>
              <option v-for="mood in moods" :key="mood" :value="mood">{{ mood }}</option>
            </select>
          </label>
          <button class="reset-btn" type="button" @click="resetFilters">重置</button>
        </div>
        <div class="stats-row">
          <div class="stat-item"><strong>{{ filteredPoems.length }}</strong><span>当前作品</span></div>
          <div class="stat-item"><strong>{{ authors.length }}</strong><span>收录诗人</span></div>
          <div class="stat-item"><strong>{{ totalLikes }}</strong><span>总获赞数</span></div>
        </div>
      </section>

      <!-- 加载状态 -->
      <section v-if="isLoading" class="loading-state">
        <div class="skeleton-grid">
          <div v-for="i in 6" :key="i" class="skeleton-card">
            <div class="skeleton-visual" />
            <div class="skeleton-body">
              <div class="skeleton-line short" />
              <div class="skeleton-line" />
              <div class="skeleton-line long" />
            </div>
          </div>
        </div>
      </section>

      <!-- 作品网格 -->
      <section v-else-if="filteredPoems.length" class="poem-grid" ref="gridRef">
        <article v-for="poem in visiblePoems" :key="poem.id" class="poem-card" @click="openDetail(poem)">
          <div class="card-visual" :style="{ background: poem.background || defaultBackground(poem.style) }">
            <div class="visual-mist" />
            <div class="visual-content">
              <span class="style-badge">{{ styleLabel(poem.style) }}</span>
              <p class="poem-line">{{ poem.content }}</p>
            </div>
          </div>
          <div class="card-body">
            <div class="card-header">
              <div>
                <p class="poem-author">{{ poem.author }}</p>
                <h2 class="poem-title">{{ poem.title }}</h2>
              </div>
              <span class="mood-tag" :style="{ background: poem.accent || 'rgba(212,165,116,0.35)' }">{{ poem.mood }}</span>
            </div>
            <p class="poem-desc">{{ poem.description }}</p>
            <div class="card-footer">
              <div class="interaction-buttons">
                <button class="interaction-btn" :class="{ active: poem.liked }" @click.stop="toggleLike(poem)">
                  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" :fill="poem.liked ? 'currentColor' : 'none'" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
                  </svg>
                  <span>{{ poem.likes }}</span>
                </button>
                <button class="interaction-btn" :class="{ active: poem.collected }" @click.stop="toggleCollect(poem)">
                  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/>
                  </svg>
                  <span>{{ poem.collects }}</span>
                </button>
              </div>
              <span class="year-info">{{ poem.year || poem.dynasty }}</span>
            </div>
          </div>
        </article>
      </section>

      <!-- 空状态 -->
      <section v-else class="empty-state">
        <div class="empty-icon">
          <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>
          </svg>
        </div>
        <h2>没有匹配的作品</h2>
        <p>可以换一个作者或风格再看看</p>
      </section>

      <!-- 加载更多触发器 -->
      <div v-if="hasMore" ref="loadMoreRef" class="load-more-trigger">
        <span v-if="loadingMore" class="loading-spinner"/>
        <span v-else class="load-more-hint">向下滚动加载更多</span>
      </div>
    </main>

    <!-- 详情模态框 -->
    <Teleport to="body">
      <Transition name="modal-fade">
        <div v-if="detailPoem" class="detail-overlay" @click="closeDetail">
          <div class="detail-modal" @click.stop>
            <button class="detail-close" @click="closeDetail">
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
              </svg>
            </button>
            <div class="detail-content">
              <div class="detail-visual" :style="{ background: detailPoem.background || defaultBackground(detailPoem.style) }">
                <div class="visual-mist" />
                <div class="visual-content">
                  <span class="style-badge">{{ styleLabel(detailPoem.style) }}</span>
                  <p class="poem-line">{{ detailPoem.content }}</p>
                </div>
              </div>
              <div class="detail-info">
                <div class="detail-header">
                  <div>
                    <p class="detail-author">{{ detailPoem.author }}</p>
                    <h1 class="detail-title">{{ detailPoem.title }}</h1>
                  </div>
                </div>
                <p class="detail-description">{{ detailPoem.description }}</p>
                <div class="detail-meta">
                  <div class="meta-item"><span class="meta-label">创作年份</span><span class="meta-value">{{ detailPoem.year || detailPoem.dynasty || '—' }}</span></div>
                  <div class="meta-item"><span class="meta-label">风格</span><span class="meta-value">{{ styleLabel(detailPoem.style) }}</span></div>
                  <div class="meta-item"><span class="meta-label">情感</span><span class="meta-value">{{ detailPoem.mood }}</span></div>
                </div>
                <div class="detail-actions">
                  <button class="action-btn primary" @click="toggleLike(detailPoem)">
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" :fill="detailPoem.liked ? 'currentColor' : 'none'" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
                    </svg>
                    {{ detailPoem.likes }} 点赞
                  </button>
                  <button class="action-btn secondary" @click="toggleCollect(detailPoem)">
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/>
                    </svg>
                    {{ detailPoem.collects }} 收藏
                  </button>
                  <button class="action-btn secondary" @click="goToStudio(detailPoem)">
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M12 19V5M5 12l7-7 7 7"/>
                    </svg>
                    创作相似
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onBeforeUnmount } from 'vue'
import { gsap } from 'gsap'
import { useRouter } from 'vue-router'
import { galleryApi } from '../api'
import AppNavbar from '../components/AppNavbar.vue'

const router = useRouter()
const PAGE_SIZE = 12

const styles = [
  { value: 'ink', label: '水墨风' },
  { value: 'classical', label: '古典长卷' },
  { value: 'modern', label: '现代拼贴' },
  { value: 'abstract', label: '氛围抽象' }
]

const moods = ['思乡', '壮阔', '清新', '孤寂', '豪放', '婉约', '闲适', '悲愤']

// ── 本地 mock 数据（后端不可用时的降级方案）──
const MOCK_POEMS = [
  { id: 1, title: '静夜思', author: '李白', content: '床前明月光，疑是地上霜。', description: '以室内月色和含蓄的思乡情绪为主体，整体气氛宁静克制。通过窗前明月的意象，表达诗人对故乡的深切思念。', style: 'ink', mood: '思乡', curator: '月色档案', year: '2026 渲染', accent: 'rgba(212,165,116,0.35)', background: 'radial-gradient(circle at top, rgba(246,226,197,0.95), rgba(79,70,65,0.18) 40%, rgba(23,23,23,0.92) 100%)', likes: 328, collects: 156, liked: false, collected: false },
  { id: 2, title: '望庐山瀑布', author: '李白', content: '飞流直下三千尺，疑是银河落九天。', description: '强化瀑布垂落与云雾层叠，突出山体纵深与大开大合的气势。以壮观的瀑布景象展现诗人豪迈的情怀。', style: 'classical', mood: '壮阔', curator: '云岚工作室', year: '2026 渲染', accent: 'rgba(123,173,201,0.35)', background: 'linear-gradient(160deg, rgba(221,235,240,0.98), rgba(135,169,186,0.85) 45%, rgba(37,58,76,0.96))', likes: 512, collects: 243, liked: false, collected: false },
  { id: 3, title: '春晓', author: '孟浩然', content: '春眠不觉晓，处处闻啼鸟。', description: '画面以鸟鸣、晨雾和花影来表达春晓的流动感。捕捉春天清晨的生机与活力，通过听觉与视觉意象的结合展现春日美好。', style: 'modern', mood: '清新', curator: '春序实验室', year: '2026 渲染', accent: 'rgba(140,172,119,0.35)', background: 'linear-gradient(145deg, rgba(241,236,200,0.98), rgba(186,212,175,0.9) 48%, rgba(95,133,98,0.98))', likes: 287, collects: 198, liked: false, collected: false },
  { id: 4, title: '江雪', author: '柳宗元', content: '孤舟蓑笠翁，独钓寒江雪。', description: '用大量留白、冷色和单人主体，构建出寒意与孤独并存的空间。渔翁独钓的画面蕴含着诗人仕途失意的落寞与不甘。', style: 'abstract', mood: '孤寂', curator: '寒意工坊', year: '2026 渲染', accent: 'rgba(160,172,187,0.4)', background: 'radial-gradient(circle at 20% 20%, rgba(255,255,255,0.92), rgba(195,205,219,0.9) 35%, rgba(80,96,116,0.94) 100%)', likes: 445, collects: 221, liked: false, collected: false },
  { id: 5, title: '登鹳雀楼', author: '王之涣', content: '白日依山尽，黄河入海流。', description: '以壮阔的日落景象和黄河奔流的画面，展现诗人登高望远的胸襟。', style: 'classical', mood: '壮阔', curator: '山河画廊', year: '2026 渲染', accent: 'rgba(212,165,116,0.4)', background: 'linear-gradient(170deg, rgba(255,200,150,0.95), rgba(180,130,80,0.85) 40%, rgba(60,40,30,0.95))', likes: 398, collects: 187, liked: false, collected: false },
  { id: 6, title: '相思', author: '王维', content: '红豆生南国，春来发几枝。', description: '以红豆为意象表达深深思念之情。画面以红豆为主体，背景是南国春景，含蓄而深沉地寄托绵绵情思。', style: 'ink', mood: '婉约', curator: '红豆诗社', year: '2026 渲染', accent: 'rgba(180,80,80,0.35)', background: 'radial-gradient(circle at center, rgba(255,200,200,0.9), rgba(200,100,100,0.8) 40%, rgba(80,40,40,0.95))', likes: 356, collects: 234, liked: false, collected: false },
  { id: 7, title: '鸟鸣涧', author: '王维', content: '人闲桂花落，夜静春山空。', description: '描绘春夜山涧的静谧景象，桂花飘落、鸟儿啼鸣，以动衬静，表现诗人内心的闲适与宁静。', style: 'abstract', mood: '闲适', curator: '空山诗语', year: '2026 渲染', accent: 'rgba(150,200,150,0.4)', background: 'radial-gradient(circle at top, rgba(200,240,200,0.9), rgba(100,180,100,0.7) 35%, rgba(30,60,30,0.95))', likes: 289, collects: 167, liked: false, collected: false },
  { id: 8, title: '出塞', author: '王昌龄', content: '秦时明月汉时关，万里长征人未还。', description: '以苍凉的边塞景象表达对戍边将士的同情和对和平的渴望。', style: 'modern', mood: '悲愤', curator: '边塞诗廊', year: '2026 渲染', accent: 'rgba(180,160,140,0.4)', background: 'linear-gradient(155deg, rgba(200,180,160,0.95), rgba(140,120,100,0.85) 45%, rgba(60,50,40,0.96))', likes: 423, collects: 198, liked: false, collected: false }
]

// ── 状态 ──
const poems = ref([])
const searchQuery = ref('')
const selectedAuthor = ref('')
const selectedStyle = ref('')
const selectedMood = ref('')
const detailPoem = ref(null)
const isLoading = ref(true)
const loadingMore = ref(false)
const useMockData = ref(false)
const displayCount = ref(PAGE_SIZE)
const gridRef = ref(null)
const loadMoreRef = ref(null)

let searchTimer = null
let observer = null

// ── 计算属性 ──
const authors = computed(() => [...new Set(poems.value.map(p => p.author))].sort())

const filteredPoems = computed(() => {
  let result = poems.value
  if (selectedAuthor.value) result = result.filter(p => p.author === selectedAuthor.value)
  if (selectedStyle.value) result = result.filter(p => p.style === selectedStyle.value)
  if (selectedMood.value) result = result.filter(p => p.mood === selectedMood.value)
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase()
    result = result.filter(p => p.title.includes(q) || p.content.includes(q) || p.author.includes(q))
  }
  return result
})

const visiblePoems = computed(() => filteredPoems.value.slice(0, displayCount.value))
const hasMore = computed(() => displayCount.value < filteredPoems.value.length)
const totalLikes = computed(() => poems.value.reduce((sum, p) => sum + (p.likes || 0), 0))

// ── 样式默认值 ──
const STYLE_BG = {
  ink: 'radial-gradient(circle at top, rgba(246,226,197,0.95), rgba(79,70,65,0.18) 40%, rgba(23,23,23,0.92) 100%)',
  classical: 'linear-gradient(160deg, rgba(221,235,240,0.98), rgba(135,169,186,0.85) 45%, rgba(37,58,76,0.96))',
  modern: 'linear-gradient(155deg, rgba(248,215,170,0.96), rgba(150,121,92,0.74) 35%, rgba(36,30,27,0.96) 100%)',
  abstract: 'linear-gradient(145deg, rgba(233,228,245,0.98), rgba(171,157,198,0.88) 44%, rgba(74,64,102,0.96))'
}
const defaultBackground = (style) => STYLE_BG[style] || STYLE_BG.ink

// ── 数据加载 ──
async function loadPoems() {
  isLoading.value = true
  useMockData.value = false
  try {
    const params = {
      limit: 100,
      author: selectedAuthor.value || undefined,
      style: selectedStyle.value || undefined,
      mood: selectedMood.value || undefined,
      search: searchQuery.value || undefined
    }
    const data = await galleryApi.getPoems(params)
    poems.value = (data || []).map(p => ({
      ...p,
      liked: false,
      collected: false,
      curator: p.curator || 'AI 生成',
      background: p.background || defaultBackground(p.style),
      accent: p.accent || 'rgba(212,165,116,0.35)'
    }))
    if (!data || data.length === 0) {
      // 后端返回空数据，降级为 mock 数据
      useMockData.value = true
      poems.value = [...MOCK_POEMS]
    }
  } catch {
    // API 不可用，降级为本地 mock 数据
    useMockData.value = true
    poems.value = [...MOCK_POEMS]
  } finally {
    isLoading.value = false
    displayCount.value = PAGE_SIZE
  }
}

function onSearchChange() {
  if (searchTimer) clearTimeout(searchTimer)
  searchTimer = setTimeout(() => loadPoems(), 300)
}

function resetFilters() {
  searchQuery.value = ''
  selectedAuthor.value = ''
  selectedStyle.value = ''
  selectedMood.value = ''
  loadPoems()
}

function loadMore() {
  if (!hasMore.value || loadingMore.value) return
  loadingMore.value = true
  // 模拟渐进加载，扩展 displayCount
  setTimeout(() => {
    displayCount.value = Math.min(displayCount.value + PAGE_SIZE, filteredPoems.value.length)
    loadingMore.value = false
  }, 150)
}

// ── 无限滚动观察器 ──
function setupObserver() {
  if (observer) observer.disconnect()
  if (!loadMoreRef.value) return
  observer = new IntersectionObserver((entries) => {
    if (entries[0].isIntersecting && hasMore.value && !loadingMore.value) {
      loadMore()
    }
  }, { rootMargin: '200px' })
  observer.observe(loadMoreRef.value)
}

// ── 交互 ──
const styleLabel = (value) => styles.find(s => s.value === value)?.label ?? value

async function toggleLike(poem) {
  poem.liked = !poem.liked
  poem.likes += poem.liked ? 1 : -1
  if (!useMockData.value) {
    try {
      if (poem.liked) await galleryApi.likePoem(poem.id)
    } catch { /* 网络错误静默处理 */ }
  }
}

async function toggleCollect(poem) {
  poem.collected = !poem.collected
  poem.collects += poem.collected ? 1 : -1
  if (!useMockData.value) {
    try {
      if (poem.collected) await galleryApi.collectPoem(poem.id)
    } catch { /* 网络错误静默处理 */ }
  }
}

function openDetail(poem) { detailPoem.value = poem; document.body.style.overflow = 'hidden' }
function closeDetail() { detailPoem.value = null; document.body.style.overflow = '' }

function goToStudio(poem) {
  router.push({ path: '/studio', query: { prompt: poem.content } })
  closeDetail()
}

// ── 生命周期 ──
onMounted(() => {
  loadPoems()
  gsap.timeline({ defaults: { ease: 'power3.out', duration: 0.7 } })
    .fromTo('.hero-copy', { y: 28, opacity: 0 }, { y: 0, opacity: 1 })
    .fromTo('.filter-section', { y: 24, opacity: 0 }, { y: 0, opacity: 1 }, '-=0.35')
    .fromTo('.poem-card', { y: 30, opacity: 0 }, { y: 0, opacity: 1, stagger: 0.08 }, '-=0.35')
})

onBeforeUnmount(() => {
  if (observer) observer.disconnect()
  if (searchTimer) clearTimeout(searchTimer)
})
</script>

<style scoped>
.gallery-shell { min-height: 100vh; min-height: 100dvh; position: relative; overflow-x: hidden; }
.gallery-overlay {
  position: fixed; inset: 0;
  background: linear-gradient(180deg, rgba(255,251,246,0.18), rgba(255,251,246,0.4)),
              radial-gradient(circle at 18% 18%, rgba(205,150,86,0.15), transparent 20%);
  pointer-events: none; z-index: 0;
}

.gallery-main { position: relative; z-index: 1; width: min(1180px, calc(100% - 2rem)); margin: 0 auto; padding: 7rem 0 4rem; }

/* 头部 */
.hero-copy { display: grid; gap: 0.75rem; justify-items: center; text-align: center; max-width: 800px; margin: 0 auto 3rem; }
.hero-kicker { margin: 0; font-size: 0.8rem; letter-spacing: 0.25em; text-transform: uppercase; color: var(--color-text-accent); }
.hero-title { margin: 0; font-size: 2.4rem; line-height: 1.2; color: var(--color-text-primary); font-family: var(--font-serif); font-weight: 700; }
.hero-subtitle { max-width: 700px; margin: 0; font-size: 1rem; line-height: 1.8; color: #5b534b; }

/* 筛选区 */
.filter-section {
  background: rgba(255,252,248,0.82); border-radius: var(--radius-5xl); padding: 1.5rem 1.75rem;
  border: 1px solid rgba(143,117,87,0.1); backdrop-filter: blur(16px); box-shadow: var(--shadow-sm);
  margin-bottom: 2rem;
}
.filter-row { display: flex; flex-wrap: wrap; gap: 1rem; align-items: flex-end; }
.search-box {
  display: flex; align-items: center; gap: 0.5rem; padding: 0 1rem; height: 44px;
  border-radius: var(--radius-xl); border: 1px solid rgba(140,113,80,0.14);
  background: rgba(255,255,255,0.9); color: var(--color-text-hint); min-width: 250px; flex: 1;
}
.search-input { flex: 1; border: none; background: transparent; font-size: 0.95rem; color: #2e251d; outline: none; }
.search-input::placeholder { color: var(--color-text-hint); }
.filter-item { display: grid; gap: 0.4rem; min-width: 140px; }
.filter-label { font-size: 0.75rem; color: var(--color-text-muted); text-transform: uppercase; letter-spacing: 0.12em; }
.filter-select {
  height: 44px; border-radius: var(--radius-xl); border: 1px solid rgba(140,113,80,0.14);
  background: rgba(255,255,255,0.9); color: #2e251d; padding: 0 1rem; font-size: 0.95rem;
  cursor: pointer; transition: border-color var(--transition-smooth);
}
.filter-select:focus { outline: none; border-color: var(--border-color-focus); }
.reset-btn {
  height: 44px; min-width: 80px; border-radius: var(--radius-xl);
  border: 1px solid rgba(140,113,80,0.14); background: rgba(255,255,255,0.9);
  color: #4c4035; font-size: 0.95rem; cursor: pointer; transition: all var(--transition-smooth);
}
.reset-btn:hover { background: var(--bg-dark-btn); color: var(--color-text-on-primary); border-color: var(--bg-dark-btn); }

.stats-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-top: 1.5rem; padding-top: 1.5rem; border-top: 1px solid rgba(143,117,87,0.1); }
.stat-item { display: grid; gap: 0.25rem; padding: 1rem 1.25rem; border-radius: var(--radius-3xl); background: rgba(255,255,255,0.72); text-align: center; }
.stat-item strong { font-size: 1.6rem; font-family: var(--font-serif); color: var(--color-text-primary); }
.stat-item span { color: #726659; font-size: 0.88rem; }

/* 加载骨架屏 */
.loading-state { padding: 2rem 0; }
.skeleton-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 1.5rem; }
.skeleton-card { border-radius: var(--radius-4xl); overflow: hidden; background: rgba(255,252,248,0.85); }
.skeleton-visual { height: 220px; background: linear-gradient(90deg, #eee 25%, #f5f5f5 50%, #eee 75%); background-size: 200% 100%; animation: shimmer 1.5s infinite; }
.skeleton-body { padding: 1.25rem; display: grid; gap: 0.6rem; }
.skeleton-line { height: 14px; border-radius: 4px; background: linear-gradient(90deg, #eee 25%, #f5f5f5 50%, #eee 75%); background-size: 200% 100%; animation: shimmer 1.5s infinite; }
.skeleton-line.short { width: 40%; }
.skeleton-line.long { width: 80%; }
@keyframes shimmer { 0% { background-position: -200% 0; } 100% { background-position: 200% 0; } }

/* 作品网格 */
.poem-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 1.5rem; }
.poem-card {
  border-radius: var(--radius-4xl); overflow: hidden; background: var(--bg-card);
  border: 1px solid rgba(145,118,90,0.08); box-shadow: 0 4px 20px rgba(60,44,29,0.04);
  transition: all var(--transition-card); cursor: pointer;
}
.poem-card:hover { transform: translateY(-6px); box-shadow: var(--shadow-lg); }

.card-visual { position: relative; min-height: 220px; display: flex; align-items: flex-end; overflow: hidden; }
.visual-mist { position: absolute; top: auto; right: -10%; bottom: -28%; width: 200px; height: 200px; border-radius: var(--radius-full); background: radial-gradient(circle, rgba(255,255,255,0.72), transparent 68%); opacity: 0.8; }
.visual-content { position: relative; z-index: 1; width: 100%; padding: 1rem 1.25rem; background: rgba(20,18,16,0.2); backdrop-filter: blur(10px); color: #fff9f4; }
.style-badge { display: inline-flex; align-items: center; border-radius: var(--radius-full); padding: 0.3rem 0.7rem; font-size: 0.75rem; letter-spacing: 1.5px; text-transform: uppercase; background: rgba(255,255,255,0.2); }
.poem-line { margin: 0.8rem 0 0; font-size: 1rem; line-height: 1.6; font-family: var(--font-serif); }

.card-body { padding: 1.25rem; }
.card-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem; }
.poem-author { margin: 0; color: #8a7257; font-size: 0.82rem; letter-spacing: 0.08em; text-transform: uppercase; }
.poem-title { margin: 0.3rem 0 0; font-size: 1.2rem; font-family: var(--font-serif); color: var(--color-text-primary); font-weight: 700; }
.mood-tag { display: inline-flex; align-items: center; border-radius: var(--radius-full); padding: 0.3rem 0.7rem; font-size: 0.72rem; color: #423323; white-space: nowrap; }
.poem-desc { margin: 1rem 0 0; color: #5d5147; line-height: 1.7; font-size: 0.95rem; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.card-footer { margin-top: 1rem; padding-top: 1rem; border-top: 1px solid rgba(143,117,87,0.1); display: flex; justify-content: space-between; align-items: center; gap: 0.75rem; }

.interaction-buttons { display: flex; gap: 0.75rem; }
.interaction-btn { display: flex; align-items: center; gap: 0.35rem; padding: 0.4rem 0.7rem; border-radius: var(--radius-md); border: none; background: var(--bg-glass-light); color: #7b6c5c; font-size: 0.82rem; cursor: pointer; transition: all var(--transition-slow); }
.interaction-btn:hover { background: var(--bg-card-solid); }
.interaction-btn.active { background: rgba(212,165,116,0.2); color: var(--color-primary); }
.year-info { color: #7b6c5c; font-size: 0.85rem; }

/* 空状态 */
.empty-state { text-align: center; padding: 5rem 2rem; border-radius: var(--radius-6xl); background: rgba(255,255,255,0.75); border: 1px solid rgba(143,117,87,0.1); }
.empty-icon { color: var(--color-text-accent); margin-bottom: 1rem; }
.empty-state h2 { margin: 0; font-size: 1.4rem; color: var(--color-text-primary); font-family: var(--font-serif); }
.empty-state p { margin: 0.5rem 0 0; color: #726659; }

/* 加载更多触发区 */
.load-more-trigger { padding: 2rem 0; text-align: center; min-height: 60px; display: flex; align-items: center; justify-content: center; }
.load-more-hint { color: var(--color-text-hint); font-size: 0.85rem; }
.loading-spinner { width: 24px; height: 24px; border: 3px solid rgba(198,138,60,0.2); border-top-color: var(--color-primary); border-radius: 50%; animation: spin 0.8s linear infinite; display: inline-block; }
@keyframes spin { to { transform: rotate(360deg); } }

/* 详情模态框 */
.detail-overlay { position: fixed; inset: 0; z-index: var(--z-modal); background: var(--bg-overlay); backdrop-filter: blur(8px); display: flex; align-items: center; justify-content: center; padding: 2rem; }
.detail-modal { background: rgba(255,252,248,0.98); border-radius: var(--radius-6xl); max-width: 900px; width: 100%; max-height: 90vh; overflow: hidden; position: relative; }
.detail-close { position: absolute; top: 1rem; right: 1rem; z-index: 10; width: 32px; height: 32px; border-radius: 50%; border: none; background: rgba(30,24,19,0.75); color: var(--color-text-on-primary); cursor: pointer; display: flex; align-items: center; justify-content: center; transition: all var(--transition-slow); }
.detail-close:hover { background: var(--bg-dark-btn); transform: scale(1.1); }
.detail-content { display: grid; grid-template-columns: 1fr 1fr; max-height: 90vh; overflow: hidden; }
.detail-visual { min-height: 400px; display: flex; align-items: flex-end; position: relative; }
.detail-visual .visual-mist { right: -20%; bottom: -35%; width: 300px; height: 300px; }
.detail-info { padding: 2rem; overflow-y: auto; max-height: 90vh; }
.detail-header { display: flex; justify-content: flex-start; align-items: center; gap: 1rem; margin-bottom: 1.5rem; }
.detail-author { margin: 0; color: #8a7257; font-size: 0.9rem; letter-spacing: 0.1em; text-transform: uppercase; }
.detail-title { margin: 0.5rem 0 0; font-size: 2rem; font-family: var(--font-serif); color: var(--color-text-primary); }
.detail-description { color: #5d5147; line-height: 1.8; font-size: 1rem; margin-bottom: 1.5rem; }
.detail-meta { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-bottom: 1.5rem; padding: 1rem; background: var(--bg-glass-light); border-radius: var(--radius-3xl); }
.meta-item { display: grid; gap: 0.25rem; text-align: center; }
.meta-label { font-size: 0.75rem; color: var(--color-text-hint); text-transform: uppercase; letter-spacing: 0.08em; }
.meta-value { font-size: 0.9rem; color: var(--color-text-secondary); font-weight: 500; }
.detail-actions { display: flex; gap: 0.75rem; }
.action-btn { flex: 1; height: 48px; border-radius: var(--radius-xl); border: none; font-size: 0.9rem; cursor: pointer; display: flex; align-items: center; justify-content: center; gap: 0.4rem; transition: all var(--transition-slow); }
.action-btn.primary { background: linear-gradient(135deg, var(--color-primary), var(--color-primary-hover)); color: #fff; }
.action-btn.primary:hover { transform: translateY(-2px); box-shadow: var(--shadow-glow); }
.action-btn.secondary { background: var(--bg-card-solid); color: var(--color-text-secondary); border: 1px solid rgba(143,117,87,0.14); }
.action-btn.secondary:hover { background: var(--bg-card-solid); border-color: rgba(143,117,87,0.25); }

.modal-fade-enter-active { animation: fadeIn 0.3s ease; }
.modal-fade-leave-active { animation: fadeIn 0.3s ease reverse; }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

/* 响应式 */
@media (max-width: 1024px) {
  .detail-content { grid-template-columns: 1fr; }
  .detail-visual { min-height: 220px; }
  .stats-row { grid-template-columns: 1fr; }
}
@media (max-width: 768px) {
  .gallery-main { width: min(100%, calc(100% - 1rem)); padding: 6rem 0 2.5rem; }
  .filter-row { flex-direction: column; }
  .search-box, .filter-item { min-width: 0; width: 100%; }
  .filter-select, .reset-btn { width: 100%; }
  .poem-grid { grid-template-columns: 1fr; }
  .detail-meta { grid-template-columns: 1fr; }
  .detail-actions { flex-direction: column; }
}
</style>
