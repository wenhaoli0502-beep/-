import { computed, nextTick, ref } from 'vue'

const MAX_DRAWING_HISTORY = 15

const colorPresets = [
  '#1f1914', '#4a3f35', '#7a6a5b', '#9a8a7a',
  '#c9a67a', '#a68058', '#8b6c52', '#6b5a48',
  '#c68a3c', '#8aad77', '#7b9fad', '#ad7b7b',
  '#ffffff', '#f5f5f5', '#e8e0d5', '#d6c8b8'
]

export function useCanvas() {
  const drawingCanvas = ref(null)
  const isDrawing = ref(false)
  const currentTool = ref('brush')
  const currentColor = ref('#1f1914')
  const brushSize = ref(3)
  const showColorPanel = ref(false)
  const drawingHistory = ref([])
  const historyIndex = ref(-1)
  const menuOpen = ref(false)
  const initialCanvasData = ref('')
  const hasDrawnContent = ref(false)
  let resizeObserver = null

  // ── 同步快照：_syncBuffer 跑完后记下"buffer 是按什么 CSS 尺寸/DPR 建的"
  // 用于 getPosition 做正确坐标变换，避免运行时读 window.devicePixelRatio 失同步
  const appliedCssW = ref(0)
  const appliedCssH = ref(0)
  let dprMediaQuery = null
  let onDprChange = null

  const workMode = ref('drawing')
  const previousMode = ref('drawing')
  const showEditModal = ref(false)

  const hasContent = computed(() => {
    if (workMode.value === 'drawing') return hasDrawnContent.value
    return false
  })

  const canUndo = computed(() => historyIndex.value > 0)
  const canRedo = computed(() => historyIndex.value < drawingHistory.value.length - 1)

  // ── 获取画布 CSS 显示尺寸（始终从实际渲染尺寸读取，不依赖缓冲区推算）──
  const _cssSize = () => {
    const canvas = drawingCanvas.value
    if (!canvas) return { w: 0, h: 0 }
    const rect = canvas.getBoundingClientRect()
    return { w: rect.width, h: rect.height }
  }

  // ── 核心：调整缓冲区匹配当前显示尺寸 ──
  // 关键：resize/DPR 变化只更新 buffer 内容，**不修改 drawingHistory/historyIndex**。
  // 否则用户每拖一次窗口就产生一个撤销步骤，撤销时会回到 resize 前的画布。
  const _syncBuffer = () => {
    const canvas = drawingCanvas.value
    if (!canvas) return
    const dpr = window.devicePixelRatio || 1
    const { w: cssW, h: cssH } = _cssSize()
    if (cssW === 0 || cssH === 0) return

    // 早返回：buffer 已经匹配当前 CSS 尺寸 × DPR，无需重建。
    const targetW = Math.round(cssW * dpr)
    const targetH = Math.round(cssH * dpr)
    if (canvas.width === targetW && canvas.height === targetH && appliedCssW.value === cssW) {
      return
    }

    const isFirstInit = canvas.width === 0 || canvas.height === 0

    // 保存当前内容（仅 resize 用，不入撤销栈）
    const prevImage = new Image()
    let hasPrevContent = false
    if (!isFirstInit) {
      try {
        const prevData = canvas.toDataURL('image/png')
        if (prevData !== initialCanvasData.value) {
          prevImage.src = prevData
          hasPrevContent = true
        }
      } catch (_) { /* ignore */ }
    }

    canvas.width = targetW
    canvas.height = targetH

    const ctx = canvas.getContext('2d')
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    ctx.imageSmoothingEnabled = true
    ctx.imageSmoothingQuality = 'high'

    // 填充背景色
    ctx.fillStyle = '#faf9f7'
    ctx.fillRect(0, 0, cssW, cssH)

    // 恢复之前的内容
    if (hasPrevContent) {
      const restore = () => { ctx.drawImage(prevImage, 0, 0, cssW, cssH) }
      if (prevImage.complete) { restore() } else { prevImage.onload = restore }
    }

    appliedCssW.value = cssW
    appliedCssH.value = cssH

    // 仅首次初始化时建立基线快照入撤销栈；后续 resize 不污染 history
    if (isFirstInit) {
      const snapshot = canvas.toDataURL()
      initialCanvasData.value = snapshot
      hasDrawnContent.value = false
      drawingHistory.value = [snapshot]
      historyIndex.value = 0
    }
  }

  const initCanvas = () => {
    nextTick(() => {
      if (!drawingCanvas.value) return
      requestAnimationFrame(() => _syncBuffer())
    })
  }

  const setupResizeObserver = () => {
    if (!drawingCanvas.value) return
    const canvas = drawingCanvas.value
    const container = canvas.parentElement
    if (!container) return

    if (resizeObserver) resizeObserver.disconnect()
    let lastWidth = 0
    let lastHeight = 0
    let resizeTimer = null
    let pendingResize = false
    let resizeFrameId = null

    resizeObserver = new ResizeObserver(() => {
      if (resizeTimer) clearTimeout(resizeTimer)
      if (resizeFrameId) cancelAnimationFrame(resizeFrameId)

      // 第一阶段：短防抖（50ms）防止频繁触发
      resizeTimer = setTimeout(() => {
        const rect = canvas.getBoundingClientRect()
        // 阈值收紧到 2px：避免亚像素抖动导致每帧重采样进而模糊累积
        if (Math.abs(rect.width - lastWidth) < 2 && Math.abs(rect.height - lastHeight) < 2) return
        lastWidth = rect.width
        lastHeight = rect.height

        // 第二阶段：使用 requestAnimationFrame 对齐渲染帧，避免布局抖动
        if (!pendingResize) {
          pendingResize = true
          resizeFrameId = requestAnimationFrame(() => {
            _syncBuffer()
            pendingResize = false
            resizeFrameId = null
          })
        }
      }, 50)
    })
    resizeObserver.observe(container)

    // ── DPR 变化监听（浏览器缩放 Ctrl+/-、外接显示器 DPI 切换都会触发）──
    // ResizeObserver 不监听 DPR 变化，所以这里要额外挂一个 matchMedia
    const installDprListener = () => {
      // 卸载旧的
      if (dprMediaQuery && onDprChange) {
        if (dprMediaQuery.removeEventListener) dprMediaQuery.removeEventListener('change', onDprChange)
        else dprMediaQuery.removeListener(onDprChange)
      }
      // 安装新的（针对当前 DPR）
      dprMediaQuery = window.matchMedia(`(resolution: ${window.devicePixelRatio}dppx)`)
      onDprChange = () => {
        _syncBuffer()
        // DPR 变化后重挂监听器，针对新的 DPR
        requestAnimationFrame(installDprListener)
      }
      if (dprMediaQuery.addEventListener) dprMediaQuery.addEventListener('change', onDprChange)
      else dprMediaQuery.addListener(onDprChange)
    }
    installDprListener()
  }

  const cleanupCanvas = () => {
    if (resizeObserver) {
      resizeObserver.disconnect()
      resizeObserver = null
    }
    if (dprMediaQuery && onDprChange) {
      if (dprMediaQuery.removeEventListener) dprMediaQuery.removeEventListener('change', onDprChange)
      else dprMediaQuery.removeListener(onDprChange)
      dprMediaQuery = null
      onDprChange = null
    }
  }

  // ── 坐标映射：屏幕坐标 → CSS 像素坐标（与 ctx.setTransform(dpr,…) 一致）──
  // 关键：不读 window.devicePixelRatio。读 _syncBuffer 当时记录的 appliedCssW/H，
  // 这样浏览器缩放（Ctrl+/-）或 DPR 改变后，坐标仍与 buffer 一致，不会漂移。
  const getPosition = (e) => {
    const canvas = drawingCanvas.value
    if (!canvas) return { x: 0, y: 0 }

    const rect = canvas.getBoundingClientRect()
    if (rect.width === 0 || rect.height === 0) return { x: 0, y: 0 }

    let clientX, clientY
    if (e.touches && e.touches.length > 0) {
      clientX = e.touches[0].clientX
      clientY = e.touches[0].clientY
    } else if (e.changedTouches && e.changedTouches.length > 0) {
      clientX = e.changedTouches[0].clientX
      clientY = e.changedTouches[0].clientY
    } else {
      clientX = e.clientX
      clientY = e.clientY
    }

    // rect 是当前显示尺寸；appliedCssW/H 是 buffer 当时按多大 CSS 建的。
    // 若 rect.width !== appliedCssW（DOM 重排但 ResizeObserver 还没触发同步），
    // 这个比例补偿能让 cursor 始终对齐 buffer 上正确的像素位置。
    const cssW = appliedCssW.value || rect.width
    const cssH = appliedCssH.value || rect.height
    const x = (clientX - rect.left) * cssW / rect.width
    const y = (clientY - rect.top) * cssH / rect.height
    return { x: Math.max(0, Math.min(x, cssW)), y: Math.max(0, Math.min(y, cssH)) }
  }

  const saveDrawingState = () => {
    if (!drawingCanvas.value) return
    const canvas = drawingCanvas.value
    historyIndex.value++
    drawingHistory.value = drawingHistory.value.slice(0, historyIndex.value)
    const imageData = canvas.toDataURL('image/png', 0.7)
    drawingHistory.value.push(imageData)

    if (drawingHistory.value.length > MAX_DRAWING_HISTORY + 1) {
      const excess = drawingHistory.value.length - (MAX_DRAWING_HISTORY + 1)
      drawingHistory.value = drawingHistory.value.slice(excess)
      historyIndex.value = drawingHistory.value.length - 1
    }
    hasDrawnContent.value = true
  }

  const _restoreFromHistory = () => {
    const canvas = drawingCanvas.value
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    const { w: cssW, h: cssH } = _cssSize()
    const img = new Image()
    img.onload = () => {
      ctx.clearRect(0, 0, cssW, cssH)
      ctx.drawImage(img, 0, 0, cssW, cssH)
      hasDrawnContent.value = historyIndex.value > 0
    }
    img.src = drawingHistory.value[historyIndex.value]
  }

  const undoDrawing = () => {
    if (!canUndo.value || !drawingCanvas.value) return
    historyIndex.value--
    _restoreFromHistory()
  }

  const redoDrawing = () => {
    if (!canRedo.value || !drawingCanvas.value) return
    historyIndex.value++
    _restoreFromHistory()
  }

  const clearCanvas = () => {
    if (!drawingCanvas.value) return
    const canvas = drawingCanvas.value
    const ctx = canvas.getContext('2d')
    const { w: cssW, h: cssH } = _cssSize()
    ctx.fillStyle = '#faf9f7'
    ctx.fillRect(0, 0, cssW, cssH)
    hasDrawnContent.value = false
    saveDrawingState()
  }

  const startDrawing = (e) => {
    e.preventDefault()
    isDrawing.value = true
    const ctx = drawingCanvas.value.getContext('2d')
    const pos = getPosition(e)
    ctx.beginPath()
    ctx.moveTo(pos.x, pos.y)

    ctx.strokeStyle = currentColor.value
    ctx.lineWidth = brushSize.value
    ctx.lineCap = 'round'
    ctx.lineJoin = 'round'
  }

  const draw = (e) => {
    if (!isDrawing.value) return
    e.preventDefault()
    const ctx = drawingCanvas.value.getContext('2d')
    const pos = getPosition(e)
    ctx.lineTo(pos.x, pos.y)
    ctx.stroke()
  }

  const stopDrawing = () => {
    if (isDrawing.value) {
      isDrawing.value = false
      saveDrawingState()
    }
  }

  const switchWorkMode = (mode) => {
    if (workMode.value === 'result' && mode !== 'result') {
      previousMode.value = mode
      showEditModal.value = true
    } else {
      workMode.value = mode
    }
  }

  const toggleMenu = () => { menuOpen.value = !menuOpen.value }

  return {
    // refs
    drawingCanvas, isDrawing, currentTool, currentColor, brushSize, showColorPanel,
    drawingHistory, historyIndex, menuOpen, initialCanvasData, hasDrawnContent,
    workMode, previousMode, showEditModal,
    // constants
    colorPresets,
    // computed
    hasContent, canUndo, canRedo,
    // canvas functions
    initCanvas, setupResizeObserver, cleanupCanvas, saveDrawingState, undoDrawing, redoDrawing, clearCanvas, startDrawing, draw, stopDrawing,
    // work mode
    switchWorkMode, toggleMenu,
  }
}
