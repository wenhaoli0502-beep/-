import { ref } from 'vue'

const historyStyleNames = {
  ink: '水墨风',
  classical: '古典长卷',
  modern: '现代拼贴',
  abstract: '氛围抽象'
}

export function useStudioHistory({ historyApi, isAuthenticated, gen, canvas }) {
  const showStudioHistory = ref(false)
  const historyLoading = ref(false)
  const studioHistoryRecords = ref([])
  const historyFilters = ref({ keyword: '', style: '' })

  const getStyleName = (style) => historyStyleNames[style] || style || '未标注'

  const formatHistoryDate = (dateStr) => {
    return new Date(dateStr).toLocaleString('zh-CN', {
      month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
    })
  }

  const loadStudioHistory = async () => {
    if (!isAuthenticated.value) return
    historyLoading.value = true
    try {
      studioHistoryRecords.value = await historyApi.getRecords({
        limit: 20,
        keyword: historyFilters.value.keyword.trim(),
        style: historyFilters.value.style
      })
    } catch (error) {
      console.error('加载个人历史失败:', error)
    } finally {
      historyLoading.value = false
    }
  }

  const toggleStudioHistory = async () => {
    if (!isAuthenticated.value) {
      window.$toast?.warning('请先登录，再查看个人创作历史。')
      return
    }
    showStudioHistory.value = !showStudioHistory.value
    if (showStudioHistory.value) await loadStudioHistory()
  }

  const restoreHistoryRecord = (record) => {
    if (record.generated_image) gen.generatedImage.value = record.generated_image
    if (record.sketch_image) {
      canvas.uploadedImage.value = record.sketch_image
      canvas.workMode.value = 'upload'
    }
    const nextStyle = gen.styles.find((s) => s.id === record.style)
    if (nextStyle) gen.selectedStyle.value = nextStyle
    showStudioHistory.value = false
  }

  return {
    showStudioHistory, historyLoading, studioHistoryRecords, historyFilters,
    getStyleName, formatHistoryDate,
    loadStudioHistory, toggleStudioHistory, restoreHistoryRecord
  }
}
