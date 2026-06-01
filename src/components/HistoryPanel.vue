<template>
  <aside class="history-panel" :class="{ open: show }">
    <div class="history-panel-header">
      <div>
        <h2>个人历史</h2>
        <p>查找登录后保存的创作记录</p>
      </div>
      <button class="history-close" type="button" @click="$emit('close')">×</button>
    </div>
    <div class="history-search-row">
      <input
        :value="filters.keyword"
        type="search"
        placeholder="搜索标题、提示词或风格"
        @input="$emit('update:filters', { ...filters, keyword: $event.target.value })"
        @keyup.enter="$emit('search')"
      />
      <select
        :value="filters.style"
        @change="$emit('update:filters', { ...filters, style: $event.target.value }); $emit('search')"
      >
        <option value="">全部</option>
        <option value="ink">水墨风</option>
        <option value="classical">古典长卷</option>
        <option value="modern">现代拼贴</option>
        <option value="abstract">氛围抽象</option>
      </select>
      <button type="button" @click="$emit('search')">查找</button>
    </div>

    <div v-if="loading" class="history-panel-state">加载中...</div>
    <div v-else-if="!records || records.length === 0" class="history-panel-state">暂无匹配历史</div>
    <div v-else class="history-panel-list">
      <button
        v-for="record in records"
        :key="record.id"
        class="history-record-item"
        type="button"
        @click="$emit('restore', record)"
      >
        <img :src="record.generated_image || record.sketch_image" alt="历史作品" />
        <span>
          <strong>{{ record.title }}</strong>
          <small>{{ getStyleName(record.style) }} · {{ formatDate(record.created_at) }}</small>
        </span>
      </button>
    </div>
  </aside>
</template>

<script setup>
defineProps({
  show: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
  records: { type: Array, default: () => [] },
  filters: { type: Object, default: () => ({ keyword: '', style: '' }) }
})

defineEmits(['close', 'search', 'restore', 'update:filters'])

const STYLE_MAP = { ink: '水墨风', classical: '古典长卷', modern: '现代拼贴', abstract: '氛围抽象' }
const getStyleName = (s) => STYLE_MAP[s] || s
const formatDate = (d) => {
  if (!d) return ''
  const dt = new Date(d)
  return `${dt.getFullYear()}-${String(dt.getMonth() + 1).padStart(2, '0')}-${String(dt.getDate()).padStart(2, '0')}`
}
</script>

<style scoped>
.history-panel {
  position: fixed; top: 5rem; right: 1.5rem; z-index: var(--z-panel);
  width: min(360px, calc(100vw - 2rem));
  max-height: calc(100vh - 6.5rem); padding: 1rem;
  border-radius: var(--radius-xl); border: 1px solid rgba(120, 103, 84, 0.16);
  background: var(--bg-glass-strong);
  box-shadow: var(--shadow-2xl); backdrop-filter: blur(12px);
  transform: translateX(calc(100% + 2rem));
  transition: transform var(--transition-slow);
  display: flex; flex-direction: column; gap: 0.85rem;
}
.history-panel.open { transform: translateX(0); }

.history-panel-header { display: flex; justify-content: space-between; gap: 1rem; }
.history-panel-header h2 { margin: 0; font-size: 1.05rem; color: var(--color-text-primary); }
.history-panel-header p { margin: 0.25rem 0 0; font-size: 0.78rem; color: var(--color-text-muted); }

.history-close {
  width: 30px; height: 30px; border: 0; border-radius: 50%;
  background: rgba(30, 24, 19, 0.08); color: var(--color-text-secondary); cursor: pointer;
  font-size: 1.2rem; line-height: 1;
}

.history-search-row {
  display: grid; grid-template-columns: 1fr 90px 54px; gap: 0.45rem;
}
.history-search-row input,
.history-search-row select,
.history-search-row button {
  min-width: 0; height: 34px; border-radius: var(--radius-md);
  border: 1px solid rgba(143, 117, 87, 0.16);
  background: var(--bg-glass); color: var(--color-text-secondary);
  font-size: 0.82rem;
}
.history-search-row input,
.history-search-row select { padding: 0 0.55rem; }
.history-search-row button {
  cursor: pointer; background: var(--bg-dark-btn); color: var(--color-text-on-primary);
}

.history-panel-state {
  min-height: 120px; display: flex; align-items: center; justify-content: center;
  color: var(--color-text-muted); font-size: 0.9rem;
}
.history-panel-list { overflow-y: auto; display: grid; gap: 0.6rem; padding-right: 0.2rem; }

.history-record-item {
  width: 100%; min-width: 0; border: 1px solid rgba(143, 117, 87, 0.14);
  border-radius: var(--radius-lg); padding: 0.45rem;
  background: rgba(255, 255, 255, 0.72);
  display: grid; grid-template-columns: 58px 1fr; gap: 0.65rem; align-items: center;
  cursor: pointer; text-align: left;
}
.history-record-item:hover { border-color: rgba(198, 138, 60, 0.38); background: var(--bg-card-hover); }
.history-record-item img {
  width: 58px; height: 58px; border-radius: var(--radius-md); object-fit: cover; background: var(--bg-page);
}
.history-record-item strong,
.history-record-item small { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.history-record-item strong { color: var(--color-text-primary); font-size: 0.86rem; }
.history-record-item small { margin-top: 0.25rem; color: var(--color-text-muted); font-size: 0.74rem; }
</style>
