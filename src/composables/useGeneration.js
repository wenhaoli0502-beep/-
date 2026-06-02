import { ref, computed } from 'vue'

const styles = [
  { id: 'ink', name: '水墨风', desc: '留白与晕染', preview: 'linear-gradient(160deg, rgba(248,228,196,0.98), rgba(191,150,104,0.88) 45%, rgba(92,66,41,0.95))' },
  { id: 'classical', name: '古典长卷', desc: '工笔细节', preview: 'linear-gradient(165deg, rgba(247,239,220,0.98), rgba(216,199,168,0.88) 40%, rgba(98,76,54,0.94))' },
  { id: 'modern', name: '现代拼贴', desc: '当代艺术', preview: 'linear-gradient(155deg, rgba(248,215,170,0.96), rgba(150,121,92,0.74) 35%, rgba(36,30,27,0.96) 100%)' },
  { id: 'abstract', name: '氛围抽象', desc: '意境表现', preview: 'linear-gradient(145deg, rgba(233,228,245,0.98), rgba(171,157,198,0.88) 44%, rgba(74,64,102,0.96))' }
]

// 分辨率选项（替代原来的比例映射）
const resolutions = [
  { id: '512x512', label: '512×512', w: 512, h: 512 },
  { id: '768x768', label: '768×768', w: 768, h: 768 },
  { id: '768x512', label: '768×512 (3:2)', w: 768, h: 512 },
  { id: '512x768', label: '512×768 (2:3)', w: 512, h: 768 },
  { id: '1024x1024', label: '1024×1024', w: 1024, h: 1024 },
  { id: '1280x720', label: '1280×720 (16:9)', w: 1280, h: 720 },
  { id: '720x1280', label: '720×1280 (9:16)', w: 720, h: 1280 },
  { id: '2048x2048', label: '2048×2048 (高分辨率)', w: 2048, h: 2048 },
]

// 默认参数预设（后端不可用时使用）
const DEFAULT_PRESETS = [
  { name: '快速预览', id: 'fast', params: { steps: 15, cfg: 7.0, denoising: 0.65 } },
  { name: '平衡质量', id: 'balanced', params: { steps: 30, cfg: 7.5, denoising: 0.75 } },
  { name: '极致质量', id: 'high', params: { steps: 50, cfg: 8.5, denoising: 0.85 } },
]

function extractErrorMessage(error) {
  if (!error) return '未知错误'
  if (typeof error.message === 'string' && error.message.trim()) {
    if (error.message.includes('Failed to fetch')) return '无法连接到后端服务，请检查网络连接和后端服务状态。'
    if (error.status) return `后端服务错误: ${error.status}`
    return error.message
  }
  return String(error)
}

export function useGeneration({ aiApi, historyApi, isAuthenticated, canvas }) {
  const selectedStyle = ref(null)
  const selectedResolution = ref('1024x1024')
  const isGenerating = ref(false)
  const generatedImage = ref(null)
  const lastSeed = ref(null)
  const aiReady = ref(false)
  const aiStatusMessage = ref('')
  const canvasPrompt = ref('')

  const availableModels = ref({})
  const selectedModel = ref('sd-txt2img')
  const selectedQuality = ref('high')

  // ── 参数预设 ──
  const paramPresets = ref(DEFAULT_PRESETS)
  const selectedPresetId = ref('balanced')
  const showParamPanel = ref(false)

  // 手动高级参数覆盖（null 表示使用预设值）
  const advancedSteps = ref(null)
  const advancedCfg = ref(null)
  const advancedDenoising = ref(null)

  const currentPreset = computed(() =>
    paramPresets.value.find(p => p.id === selectedPresetId.value) || paramPresets.value[1]
  )

  // 获取实际使用的参数（手动 > 预设 > 默认）
  const getEffectiveParams = () => {
    const preset = currentPreset.value?.params || { steps: 30, cfg: 7.5, denoising: 0.75 }
    return {
      steps: advancedSteps.value ?? preset.steps ?? 30,
      cfg: advancedCfg.value ?? preset.cfg ?? 7.5,
      denoising: advancedDenoising.value ?? preset.denoising ?? 0.75,
    }
  }

  const getSelectedResolution = () => selectedResolution.value

  // 当前模型信息：computed 避免每次模板渲染都重算
  const currentModelInfo = computed(() => {
    const models = Object.values(availableModels.value)[0] || {}
    return models[selectedModel.value] || { name: '选择模型', description: '', quality_levels: [] }
  })
  // 保留函数形式以兼容旧调用点
  const getCurrentModelInfo = () => currentModelInfo.value

  // ── 生成进度状态（轮询 /api/ai/progress）──
  const generationProgress = ref(0)       // 0..1
  const generationEta = ref(0)            // 剩余秒数
  let _progressTimer = null

  const _stopProgressPolling = () => {
    if (_progressTimer) {
      clearInterval(_progressTimer)
      _progressTimer = null
    }
  }

  const _startProgressPolling = () => {
    _stopProgressPolling()
    generationProgress.value = 0
    generationEta.value = 0
    _progressTimer = setInterval(async () => {
      try {
        const p = await aiApi.getProgress()
        if (p && typeof p.progress === 'number') {
          generationProgress.value = p.progress
          generationEta.value = p.eta_seconds || 0
        }
      } catch (_) { /* 轮询失败不打扰用户 */ }
    }, 1000)
  }

  // 加载 AI 配置和预设
  const initAIConfig = async () => {
    try {
      const config = await aiApi.getConfig()
      aiReady.value = !!config?.available
      aiStatusMessage.value = config?.status_reason || ''
      if (config?.available_models) {
        availableModels.value = config.available_models
        const firstModels = Object.values(config.available_models)[0]
        if (firstModels) {
          const modelIds = Object.keys(firstModels)
          if (modelIds.length > 0) {
            selectedModel.value = modelIds[0]
            selectedQuality.value = firstModels[modelIds[0]].default_quality || 'standard'
          }
        }
      }
    } catch (error) {
      aiReady.value = false
      aiStatusMessage.value = extractErrorMessage(error)
    }

    // 加载参数预设（独立请求，失败时使用默认值）
    try {
      const presetsData = await aiApi.getPresets()
      if (presetsData?.param_presets?.length) {
        paramPresets.value = presetsData.param_presets.map((p, i) => ({
          ...p,
          id: p.id || ['fast', 'balanced', 'high'][i] || `preset_${i}`
        }))
      }
    } catch (e) {
      console.warn('加载参数预设失败，使用默认值:', e)
    }
  }

  const selectModel = (provider, modelId) => {
    selectedModel.value = modelId
    const providerModels = availableModels.value[provider]
    if (providerModels?.[modelId]) {
      selectedQuality.value = providerModels[modelId].default_quality || 'standard'
    }
  }

  const selectPreset = (presetId) => {
    selectedPresetId.value = presetId
    // 切换预设时清除手动覆盖
    advancedSteps.value = null
    advancedCfg.value = null
    advancedDenoising.value = null
  }

  const selectQuality = (quality) => { selectedQuality.value = quality }

  const saveToHistory = async (sourceImage, generatedImg, styleId, promptText = '传统中国古风绘画') => {
    if (!isAuthenticated.value) return
    const params = getEffectiveParams()
    try {
      await historyApi.createRecord({
        title: `古风创作 - ${new Date().toLocaleString('zh-CN')}`,
        sketch_image: sourceImage,
        generated_image: generatedImg,
        style: styleId,
        prompt: promptText,
        params: JSON.stringify({
          resolution: getSelectedResolution(),
          ...params,
          preset: selectedPresetId.value,
        }),
        is_drawing: canvas.workMode.value === 'drawing'
      })
    } catch (error) {
      console.error('保存历史记录失败:', error)
    }
  }

  const generateAncientStyleImage = async () => {
    if (!canvas.hasContent.value) return
    isGenerating.value = true

    // 仅画板模式取草图；纯文生图时 sourceImage 为空（走 txt2img）
    let sourceImage
    if (canvas.workMode.value === 'drawing' && canvas.drawingCanvas.value) {
      sourceImage = canvas.drawingCanvas.value.toDataURL()
    }

    const styleId = selectedStyle.value?.id || 'ink'
    const prompt = canvasPrompt.value.trim()
    const effParams = getEffectiveParams()

    if (!aiReady.value) {
      window.$toast?.warning('AI 服务当前不可用，请先在后端配置可用的生成服务。')
      isGenerating.value = false
      return
    }

    _startProgressPolling()
    try {
      const result = await aiApi.generate({
        sketch_image: sourceImage,
        prompt,
        style: styleId,
        params: {
          ...effParams,
          resolution: getSelectedResolution(),
          model: selectedModel.value,
          quality: selectedQuality.value,
          work_mode: canvas.workMode.value,
        }
      })

      if (!result?.success || !result?.image) {
        throw new Error(result?.error || '后端未返回生成结果')
      }

      const finalGeneratedImage = result.image.startsWith('data:')
        ? result.image
        : `data:image/png;base64,${result.image}`

      generatedImage.value = finalGeneratedImage
      lastSeed.value = result.seed ?? result.params?.seed ?? null
      if (result.cached) {
        window.$toast?.info('已使用缓存结果')
      } else if (lastSeed.value != null) {
        window.$toast?.info(`Seed: ${lastSeed.value}（可保存用于复现）`)
      }
      await saveToHistory(sourceImage, finalGeneratedImage, styleId, prompt)

      if (result.warning) { console.warn('生成警告:', result.warning); window.$toast?.warning(`警告：${result.warning}`) }
    } catch (error) {
      const message = extractErrorMessage(error)
      const statusHint = aiStatusMessage.value ? `\n当前状态：${aiStatusMessage.value}` : ''
      console.error('生成失败:', error); window.$toast?.error(`生成失败：${message}${statusHint}`)
    } finally {
      _stopProgressPolling()
      generationProgress.value = 0
      generationEta.value = 0
      isGenerating.value = false
    }
  }

  const downloadGeneratedImage = () => {
    if (!generatedImage.value) return
    const link = document.createElement('a')
    link.download = `古风绘画-${new Date().getTime()}.png`
    link.href = generatedImage.value
    link.click()
  }

  return {
    // model state
    selectedStyle, selectedResolution, isGenerating, generatedImage, lastSeed, aiReady, aiStatusMessage,
    availableModels, selectedModel, selectedQuality,
    canvasPrompt,
    // parameter state
    paramPresets, selectedPresetId, showParamPanel,
    advancedSteps, advancedCfg, advancedDenoising,
    currentPreset, currentModelInfo,
    // progress state
    generationProgress, generationEta,
    // constants
    styles, resolutions,
    // functions
    getSelectedResolution, getCurrentModelInfo, getEffectiveParams, extractErrorMessage,
    initAIConfig, selectModel, selectPreset, selectQuality,
    saveToHistory, generateAncientStyleImage, downloadGeneratedImage
  }
}
