import { computed, nextTick, ref } from 'vue'
import { validateImageFile, compressImage, fileToDataURL } from '../utils'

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

  const workMode = ref('drawing')
  const previousMode = ref('drawing')
  const showEditModal = ref(false)

  const fileInput = ref(null)
  const uploadedImage = ref(null)

  const hasContent = computed(() => {
    if (workMode.value === 'upload' && uploadedImage.value) return true
    if (workMode.value === 'drawing') return hasDrawnContent.value
    return false
  })

  const canUndo = computed(() => historyIndex.value > 0)

  // ── 获取画布 CSS 显示尺寸（始终从实际渲染尺寸读取，不依赖缓冲区推算）──
  const _cssSize = () => {
    const canvas = drawingCanvas.value
    if (!canvas) return { w: 0, h: 0 }
    const rect = canvas.getBoundingClientRect()
    return { w: rect.width, h: rect.height }
  }

  // ── 核心：调整缓冲区匹配当前显示尺寸 ──
  const _syncBuffer = () => {
    const canvas = drawingCanvas.value
    if (!canvas) return
    const dpr = window.devicePixelRatio || 1
    const { w: cssW, h: cssH } = _cssSize()
    if (cssW === 0 || cssH === 0) return

    // 保存当前内容
    const prevImage = new Image()
    let hasPrevContent = false
    if (canvas.width > 0 && canvas.height > 0) {
      try {
        const prevData = canvas.toDataURL('image/png', 0.7)
        if (prevData !== initialCanvasData.value) {
          prevImage.src = prevData
          hasPrevContent = true
        }
      } catch (_) { /* ignore */ }
    }

    // 只更新缓冲区，不设置 style.width/height（让 CSS 控制显示尺寸）
    canvas.width = cssW * dpr
    canvas.height = cssH * dpr

    // 初始化/恢复上下文变换（CSS 像素空间 → 缓冲区）
    const ctx = canvas.getContext('2d')
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)

    // 填充背景色（CSS 像素空间）
    ctx.fillStyle = '#faf9f7'
    ctx.fillRect(0, 0, cssW, cssH)

    // 恢复之前的内容
    if (hasPrevContent) {
      const restore = () => { ctx.drawImage(prevImage, 0, 0, cssW, cssH) }
      if (prevImage.complete) { restore() } else { prevImage.onload = restore }
    }

    // 更新初始画布数据用于脏检查
    const snapshot = canvas.toDataURL()
    if (!hasPrevContent) {
      initialCanvasData.value = snapshot
      hasDrawnContent.value = false
      drawingHistory.value = [snapshot]
      historyIndex.value = 0
    } else {
      drawingHistory.value.push(snapshot)
      if (drawingHistory.value.length > MAX_DRAWING_HISTORY + 1) {
        drawingHistory.value = drawingHistory.value.slice(-(MAX_DRAWING_HISTORY + 1))
      }
      historyIndex.value = drawingHistory.value.length - 1
      hasDrawnContent.value = true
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
        if (Math.abs(rect.width - lastWidth) < 1 && Math.abs(rect.height - lastHeight) < 1) return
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
  }

  const cleanupCanvas = () => {
    if (resizeObserver) {
      resizeObserver.disconnect()
      resizeObserver = null
    }
  }

  // ── 坐标映射：屏幕坐标 → CSS 像素坐标（与 ctx.setTransform(dpr,…) 一致）──
  const getPosition = (e) => {
    const canvas = drawingCanvas.value
    if (!canvas) return { x: 0, y: 0 }

    const rect = canvas.getBoundingClientRect()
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

    // 缓冲区尺寸 / 显示尺寸 = 缩放比，用于补偿任何缓冲↔显示差异
    const dpr = window.devicePixelRatio || 1
    const bufW = canvas.width
    const bufH = canvas.height
    const scaleX = (bufW > 0) ? (bufW / dpr) / rect.width : 1
    const scaleY = (bufH > 0) ? (bufH / dpr) / rect.height : 1

    const cssW = bufW / dpr
    const cssH = bufH / dpr
    const x = (clientX - rect.left) * scaleX
    const y = (clientY - rect.top) * scaleY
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

  const undoDrawing = () => {
    if (!canUndo.value || !drawingCanvas.value) return
    historyIndex.value--
    const canvas = drawingCanvas.value
    const ctx = canvas.getContext('2d')
    const { w: cssW, h: cssH } = _cssSize()

    const img = new Image()
    img.onload = () => {
      ctx.clearRect(0, 0, cssW, cssH)
      ctx.drawImage(img, 0, 0, cssW, cssH)
      if (historyIndex.value === 0) hasDrawnContent.value = false
    }
    img.src = drawingHistory.value[historyIndex.value]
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

  const triggerUpload = () => {
    workMode.value = 'upload'
    if (fileInput.value) fileInput.value.click()
  }

  const processImageFile = async (file) => {
    const validation = validateImageFile(file)
    if (!validation.valid) { window.$toast?.warning(validation.message); return }
    try {
      const originalDataUrl = await fileToDataURL(file)
      const compressedDataUrl = await compressImage(originalDataUrl, {
        maxWidth: 1920, maxHeight: 1920, quality: 0.8, format: 'image/jpeg'
      })
      uploadedImage.value = compressedDataUrl
    } catch {
      window.$toast?.error('图片处理失败，请重试')
    }
  }

  const handleFileUpload = (e) => {
    const file = e.target.files[0]
    if (file) processImageFile(file)
  }

  const handleDrop = (e) => {
    const file = e.dataTransfer.files[0]
    if (file && file.type.startsWith('image/')) processImageFile(file)
  }

  const removeUploadedImage = () => {
    uploadedImage.value = null
    if (fileInput.value) fileInput.value.value = ''
  }

  return {
    // refs
    drawingCanvas, isDrawing, currentTool, currentColor, brushSize, showColorPanel,
    drawingHistory, historyIndex, menuOpen, initialCanvasData, hasDrawnContent,
    workMode, previousMode, showEditModal, fileInput, uploadedImage,
    // constants
    colorPresets,
    // computed
    hasContent, canUndo,
    // canvas functions
    initCanvas, setupResizeObserver, cleanupCanvas, saveDrawingState, undoDrawing, clearCanvas, startDrawing, draw, stopDrawing,
    // work mode
    switchWorkMode, toggleMenu,
    // upload
    triggerUpload, handleFileUpload, handleDrop, removeUploadedImage,
  }
}
