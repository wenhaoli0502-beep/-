<template>
  <div class="history-shell">
    <div class="history-overlay" />

    <AppNavbar />

    <main class="history-main">
      <section class="hero-copy">
        <h1 class="page-title">我的创作记录</h1>
        <div class="login-prompt" v-if="!isAuthenticated">
          <p>登录后即可保存和查看你的创作历史</p>
          <button class="login-btn" @click="showAuthModal = true">立即登录</button>
        </div>
      </section>

      <div class="history-content" v-if="isAuthenticated">
        <div class="filter-section">
          <div class="filter-item">
            <label>风格筛选</label>
            <select v-model="filters.style">
              <option value="">全部风格</option>
              <option value="ink">水墨风</option>
              <option value="classical">古典长卷</option>
              <option value="modern">现代拼贴</option>
              <option value="abstract">氛围抽象</option>
            </select>
          </div>
          <div class="filter-item">
            <label>开始日期</label>
            <input type="date" v-model="filters.dateFrom" />
          </div>
          <div class="filter-item">
            <label>结束日期</label>
            <input type="date" v-model="filters.dateTo" />
          </div>
          <div class="filter-item">
            <button class="search-btn" @click="loadRecords">应用筛选</button>
          </div>
        </div>

        <div class="loading-state" v-if="isLoading">
          <div class="loading-spinner"></div>
          <p>加载中...</p>
        </div>

        <div class="empty-state" v-else-if="records.length === 0">
          <div class="empty-icon">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="64" height="64">
              <path d="M19 11H5M19 11C19 16.5 14.5 21 9 21 3.5 16.5 3.5 11 3.5 5.5 8 2 12.5 2 14.5 3" />
              <path d="M12 12H12.01" />
            </svg>
          </div>
          <p>还没有创作记录</p>
          <p class="empty-hint">前往创作室开始你的第一次创作</p>
          <button class="go-studio-btn" @click="goToStudio">去创作室</button>
        </div>

        <div class="records-grid" v-else>
          <div class="record-card" v-for="record in records" :key="record.id">
            <div class="record-images">
              <div class="image-wrapper">
                <img :src="record.sketch_image" alt="草图" class="sketch-image" v-if="record.sketch_image" />
                <div class="no-image" v-else>暂无草图</div>
                <span class="image-label">草图</span>
              </div>
              <div class="arrow-divider">
                <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="5" y1="12" x2="19" y2="12"></line><polyline points="12 5 19 12 12 19"></polyline></svg>
              </div>
              <div class="image-wrapper">
                <img :src="record.generated_image" alt="生成" class="generated-image" v-if="record.generated_image" />
                <div class="no-image" v-else>待生成</div>
                <span class="image-label">生成</span>
              </div>
            </div>
            <div class="record-info">
              <h3 class="record-title">{{ record.title }}</h3>
              <div class="record-meta">
                <span class="style-tag" v-if="record.style">{{ getStyleName(record.style) }}</span>
                <span class="date-tag">{{ formatDate(record.created_at) }}</span>
              </div>
              <div class="record-actions">
                <button class="action-btn view-btn" @click="viewRecord(record)">查看</button>
                <button class="action-btn delete-btn" @click="deleteRecord(record.id)">删除</button>
              </div>
            </div>
          </div>
        </div>

        <div class="load-more" v-if="hasMore && !isLoading">
          <button class="load-more-btn" @click="loadMore">加载更多</button>
        </div>
      </div>
    </main>

    <AuthModal :show="showAuthModal" @close="showAuthModal = false" @success="handleAuthSuccess" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { historyApi } from '../api'
import AuthModal from '../components/AuthModal.vue'
import AppNavbar from '../components/AppNavbar.vue'

const router = useRouter()
const { isAuthenticated } = useUserStore()

const records = ref([])
const isLoading = ref(false)
const showAuthModal = ref(false)
const hasMore = ref(true)
const skip = ref(0)
const LIMIT = 12

const filters = ref({ style: '', dateFrom: '', dateTo: '' })

const styleNames = { ink: '水墨风', classical: '古典长卷', modern: '现代拼贴', abstract: '氛围抽象' }

const getStyleName = (style) => styleNames[style] || style

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  if (diff < 604800000) return `${Math.floor(diff / 86400000)}天前`
  return date.toLocaleDateString('zh-CN', { year: 'numeric', month: 'short', day: 'numeric' })
}

const loadRecords = async (reset = true) => {
  if (!isAuthenticated.value) return
  isLoading.value = true
  try {
    const params = {
      skip: reset ? 0 : skip.value,
      limit: LIMIT,
      ...(filters.value.style && { style: filters.value.style }),
      ...(filters.value.dateFrom && { dateFrom: filters.value.dateFrom }),
      ...(filters.value.dateTo && { dateTo: filters.value.dateTo })
    }
    const data = await historyApi.getRecords(params)
    if (reset) { records.value = data; skip.value = LIMIT }
    else { records.value.push(...data); skip.value += LIMIT }
    hasMore.value = data.length === LIMIT
  } catch (error) {
    console.error('加载历史记录失败:', error)
  } finally {
    isLoading.value = false
  }
}

const loadMore = () => loadRecords(false)

const deleteRecord = async (id) => {
  if (!confirm('确定要删除这条记录吗？')) return
  try { await historyApi.deleteRecord(id); records.value = records.value.filter(r => r.id !== id) }
  catch (err) { console.error('删除失败:', err); window.$toast?.error('删除失败，请重试') }
}

const viewRecord = (record) => router.push({ path: '/studio', query: { prompt: record.prompt || record.title } })
const goToStudio = () => router.push('/studio')
const handleAuthSuccess = () => { showAuthModal.value = false; loadRecords() }

onMounted(() => { if (isAuthenticated.value) loadRecords() })
</script>

<style scoped>
.history-shell { min-height: 100vh; min-height: 100dvh; position: relative; }
.history-overlay { position: fixed; inset: 0; background: linear-gradient(180deg, rgba(255,251,246,0.18), rgba(255,251,246,0.4)), radial-gradient(circle at 18% 18%, rgba(205,150,86,0.15), transparent 20%); pointer-events: none; z-index: 0; }
.history-main { position: relative; z-index: 1; width: min(1400px, calc(100% - 2rem)); margin: 0 auto; padding: 7rem 0 4rem; }

.hero-copy { text-align: center; margin-bottom: 2.5rem; }
.page-title { font-size: 2.4rem; color: #1f1914; margin: 0 0 1.5rem; font-family: 'Noto Serif SC', serif; font-weight: 700; }

.login-prompt { background: rgba(255,255,255,0.85); border-radius: 18px; padding: 2.5rem 2rem; max-width: 480px; margin: 0 auto; box-shadow: 0 4px 24px rgba(82,62,40,0.06); border: 1px solid rgba(180,140,100,0.12); }
.login-prompt p { color: #5b534b; margin: 0 0 1.25rem; font-size: 1.05rem; }
.login-btn { padding: 12px 32px; border: none; border-radius: 12px; background: linear-gradient(135deg, #c68a3c, #b57d35); color: #fff; font-size: 1rem; font-weight: 600; cursor: pointer; transition: all 0.25s ease; }
.login-btn:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(198,138,60,0.4); }

.history-content { max-width: 1400px; margin: 0 auto; }

.filter-section { display: flex; flex-wrap: wrap; gap: 1rem; background: rgba(255,252,248,0.82); padding: 1.5rem 1.75rem; border-radius: 18px; margin-bottom: 2rem; box-shadow: 0 4px 24px rgba(82,62,40,0.04); align-items: flex-end; border: 1px solid rgba(180,140,100,0.1); backdrop-filter: blur(16px); }
.filter-item { display: flex; flex-direction: column; gap: 0.5rem; flex: 1; min-width: 160px; }
.filter-item label { font-size: 0.78rem; color: #7a6a5b; font-weight: 500; text-transform: uppercase; letter-spacing: 0.08em; }
.filter-item select, .filter-item input { padding: 10px 14px; border: 1px solid rgba(143,117,87,0.18); border-radius: 10px; font-size: 0.95rem; background: rgba(255,255,255,0.8); transition: all 0.2s; color: #2e251d; }
.filter-item select:focus, .filter-item input:focus { outline: none; border-color: #c68a3c; box-shadow: 0 0 0 3px rgba(198,138,60,0.08); }
.search-btn { padding: 10px 24px; border: none; border-radius: 10px; background: linear-gradient(135deg, #c68a3c, #b57d35); color: #fff; font-weight: 600; cursor: pointer; transition: all 0.25s ease; }
.search-btn:hover { transform: translateY(-2px); box-shadow: 0 4px 16px rgba(198,138,60,0.3); }

.loading-state { text-align: center; padding: 4rem; }
.loading-spinner { width: 40px; height: 40px; border: 3px solid rgba(198,138,60,0.15); border-top-color: #c68a3c; border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto 1.25rem; }
@keyframes spin { to { transform: rotate(360deg); } }

.empty-state { text-align: center; padding: 5rem 2rem; background: rgba(255,252,248,0.82); border-radius: 20px; box-shadow: 0 4px 24px rgba(82,62,40,0.04); border: 1px solid rgba(180,140,100,0.1); }
.empty-icon { color: #c68a3c; margin: 0 auto 1.5rem; opacity: 0.4; }
.empty-state p { color: #5b534b; font-size: 1.1rem; margin: 0 0 0.5rem; }
.empty-hint { color: #8b7a68; font-size: 0.9rem; }
.go-studio-btn { margin-top: 1.5rem; padding: 14px 40px; border: none; border-radius: 14px; background: linear-gradient(135deg, #c68a3c, #b57d35); color: #fff; font-size: 1rem; font-weight: 600; cursor: pointer; transition: all 0.25s ease; }
.go-studio-btn:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(198,138,60,0.4); }

.records-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 1.5rem; }
.record-card { background: rgba(255,252,248,0.85); border-radius: 16px; overflow: hidden; box-shadow: 0 4px 20px rgba(82,62,40,0.04); border: 1px solid rgba(180,140,100,0.1); transition: all 0.3s ease; }
.record-card:hover { transform: translateY(-4px); box-shadow: 0 12px 32px rgba(82,62,40,0.08); }
.record-images { display: flex; align-items: stretch; background: linear-gradient(135deg, rgba(250,249,247,0.9), rgba(240,236,228,0.5)); padding: 1rem; gap: 0.75rem; }
.image-wrapper { flex: 1; position: relative; border-radius: 10px; overflow: hidden; background: #fff; box-shadow: 0 2px 8px rgba(82,62,40,0.06); aspect-ratio: 4/3; display: flex; align-items: center; justify-content: center; }
.sketch-image, .generated-image { width: 100%; height: 100%; object-fit: cover; }
.no-image { color: #a89888; font-size: 0.85rem; }
.image-label { position: absolute; bottom: 6px; left: 6px; background: rgba(0,0,0,0.65); color: #fff; padding: 2px 8px; border-radius: 6px; font-size: 0.7rem; font-weight: 600; }
.arrow-divider { display: flex; align-items: center; color: #c68a3c; flex-shrink: 0; }
.record-info { padding: 1.25rem; }
.record-title { font-size: 1.05rem; color: #1f1914; margin: 0 0 0.75rem; font-weight: 600; font-family: 'Noto Serif SC', serif; }
.record-meta { display: flex; gap: 0.6rem; margin-bottom: 1rem; flex-wrap: wrap; }
.style-tag, .date-tag { padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 500; }
.style-tag { background: rgba(198,138,60,0.12); color: #a6712e; }
.date-tag { background: rgba(92,80,69,0.06); color: #5b534b; }
.record-actions { display: flex; gap: 0.75rem; }
.action-btn { padding: 8px 20px; border: none; border-radius: 10px; font-size: 0.85rem; font-weight: 500; cursor: pointer; transition: all 0.2s; }
.view-btn { background: rgba(198,138,60,0.12); color: #a6712e; }
.view-btn:hover { background: rgba(198,138,60,0.22); }
.delete-btn { background: rgba(220,38,38,0.08); color: #dc2626; }
.delete-btn:hover { background: rgba(220,38,38,0.18); }

.load-more { text-align: center; margin-top: 2.5rem; }
.load-more-btn { padding: 14px 48px; border: 1px solid rgba(198,138,60,0.2); border-radius: 14px; background: rgba(255,255,255,0.85); color: #5b534b; font-size: 1rem; font-weight: 600; cursor: pointer; transition: all 0.25s ease; }
.load-more-btn:hover { background: rgba(198,138,60,0.08); border-color: #c68a3c; }

@media (max-width: 768px) {
  .history-main { padding: 6rem 0 2rem; width: min(100%, calc(100% - 1rem)); }
  .page-title { font-size: 2rem; }
  .filter-section { flex-direction: column; gap: 0.75rem; padding: 1.25rem; }
  .filter-item { width: 100%; }
  .records-grid { grid-template-columns: 1fr; }
}
</style>
