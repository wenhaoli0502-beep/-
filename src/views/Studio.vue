<template>
  <div class="studio-shell" id="studio-container">
    <AppNavbar />

    <main class="studio-main">
      <!-- 模式切换 -->
      <div class="mode-switcher">
        <button
          class="mode-btn"
          :class="{ active: appMode === 'canvas' }"
          @click="appMode = 'canvas'; setDefaultModel('canvas')"
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"/>
          </svg>
          画板模式
        </button>
        <button
          class="mode-btn"
          :class="{ active: appMode === 'chat' }"
          @click="appMode = 'chat'; setDefaultModel('chat')"
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
          对话模式
        </button>
      </div>

      <!-- 画板模式 -->
      <div v-if="appMode === 'canvas'" class="canvas-mode">
        <div class="main-content">
          <div class="studio-layout">
            <div class="studio-left">
              <div class="canvas-wrapper">
                <!-- AI 未就绪警告（独占一行，避免挤占工具栏） -->
                <div v-if="!gen.aiReady" class="ai-warning-banner">
                  <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
                  AI 服务未就绪，请先启动 SD WebUI (webui.bat --api)
                </div>
                <!-- 工具栏 -->
                <div class="canvas-toolbar">
                  <div class="brush-tools">
                    <div class="tool-group">
                      <div class="color-picker-wrapper">
                        <div class="color-preview" :style="{ background: canvas.currentColor }" @click="canvas.showColorPanel = !canvas.showColorPanel"/>
                        <div v-if="canvas.showColorPanel" class="color-panel">
                          <div class="color-presets">
                            <div v-for="color in canvas.colorPresets" :key="color" class="color-option" :style="{ background: color }" @click="canvas.currentColor = color"/>
                          </div>
                          <div class="color-custom">
                            <input type="color" :value="canvas.currentColor" @input="canvas.currentColor = $event.target.value" />
                            <span>自定义</span>
                          </div>
                        </div>
                      </div>
                    </div>
                    <div class="tool-divider"/>
                    <div class="tool-group">
                      <div class="brush-size-control">
                        <label>粗细</label>
                        <input type="range" :value="canvas.brushSize" min="1" max="50" class="size-slider" @input="canvas.brushSize = Number($event.target.value)" />
                        <span class="size-value">{{ canvas.brushSize }}px</span>
                      </div>
                    </div>
                    <div class="tool-divider"/>
                    <div class="tool-group">
                      <button class="tool-btn" @click="canvas.clearCanvas" title="清除画板">
                        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                          <polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/>
                        </svg>
                      </button>
                      <button class="tool-btn" @click="canvas.undoDrawing" :disabled="!canvas.canUndo" title="撤销 (Ctrl+Z)">
                        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                          <path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/>
                        </svg>
                      </button>
                      <button class="tool-btn" @click="canvas.redoDrawing" :disabled="!canvas.canRedo" title="重做 (Ctrl+Y)">
                        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                          <path d="M21 7v6h-6"/><path d="M3 17a9 9 0 0 1 9-9 9 9 0 0 1 6 2.3L21 13"/>
                        </svg>
                      </button>
                    </div>
                  </div>

                  <div class="collapsible-menu" ref="menuWrapperRef">
                    <button class="menu-toggle" @click="onToggleMenu">
                      <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="18" x2="21" y2="18"/>
                      </svg>
                      <span class="menu-text">{{ canvas.menuOpen ? '收起' : '更多' }}</span>
                    </button>
                    <Teleport to="body">
                    <div v-if="canvas.menuOpen" class="menu-content open menu-floating" :style="menuFloatStyle">
                      <div class="menu-label">当前模型</div>
                      <div class="model-display-inline">
                        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 11H5m14 0a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-6a2 2 0 0 1 2-2m14 0V9a2 2 0 0 0-2-2M5 11V9a2 2 0 0 1 2-2m0 0V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v2M7 7h10"/></svg>
                        <span>{{ gen.getCurrentModelInfo().name || '加载中...' }}</span>
                      </div>
                      <div class="menu-divider"/>
                      <div class="menu-label">高级参数</div>
                      <div class="advanced-params">
                        <div class="param-row">
                          <label>步数 <span>{{ gen.advancedSteps ?? gen.currentPreset?.params?.steps ?? 30 }}</span></label>
                          <input type="range" :value="gen.advancedSteps ?? gen.currentPreset?.params?.steps ?? 30" min="10" max="80" step="5" class="param-slider"
                            @input="gen.advancedSteps = parseInt($event.target.value)" />
                        </div>
                        <div class="param-row">
                          <label>CFG <span>{{ gen.advancedCfg ?? gen.currentPreset?.params?.cfg ?? 7.5 }}</span></label>
                          <input type="range" :value="gen.advancedCfg ?? gen.currentPreset?.params?.cfg ?? 7.5" min="1" max="20" step="0.5" class="param-slider"
                            @input="gen.advancedCfg = parseFloat($event.target.value)" />
                        </div>
                        <div class="param-row">
                          <label>降噪 <span>{{ gen.advancedDenoising ?? gen.currentPreset?.params?.denoising ?? 0.75 }}</span></label>
                          <input type="range" :value="gen.advancedDenoising ?? gen.currentPreset?.params?.denoising ?? 0.75" min="0.1" max="1.0" step="0.05" class="param-slider"
                            @input="gen.advancedDenoising = parseFloat($event.target.value)" />
                        </div>
                        <button class="param-reset-btn" @click="gen.advancedSteps = null; gen.advancedCfg = null; gen.advancedDenoising = null">重置为预设值</button>
                      </div>
                    </div>
                    </Teleport>
                  </div>

                  <!-- 风格选择器 -->
                  <div class="style-selector">
                    <button v-for="s in gen.styles" :key="s.id" class="style-chip" :class="{ active: gen.selectedStyle?.id === s.id }"
                      @click="gen.selectedStyle = s" :title="s.desc">{{ s.name }}</button>
                  </div>

                  <!-- 诗词/描述 prompt 输入 -->
                  <div class="prompt-input-group">
                    <textarea
                      v-model="gen.canvasPrompt"
                      class="canvas-prompt-input"
                      placeholder="输入诗句或画面描述（可选）"
                      rows="2"
                    />
                  </div>

                  <div class="tool-divider"/>

                  <!-- 分辨率选择 -->
                  <div class="param-inline">
                    <select :value="gen.selectedResolution" class="param-select" @change="gen.selectedResolution = $event.target.value">
                      <option v-for="r in gen.resolutions" :key="r.id" :value="r.id">{{ r.label }}</option>
                    </select>
                  </div>

                  <!-- 画质预设 -->
                  <div class="preset-selector">
                    <button v-for="p in gen.paramPresets" :key="p.id" class="preset-chip"
                      :class="{ active: gen.selectedPresetId === p.id }" @click="gen.selectPreset(p.id)"
                      :title="`步数:${p.params.steps} CFG:${p.params.cfg} 降噪:${p.params.denoising}`">{{ p.name }}</button>
                  </div>

                  <div class="tool-group generate-btn-group">
                    <button class="generate-btn" @click="gen.generateAncientStyleImage"
                      :disabled="gen.isGenerating || !canvas.hasContent || !gen.aiReady"
                      :title="!gen.aiReady ? 'AI 服务未就绪' : '生成 (Ctrl+Enter)'">
                      <span v-if="gen.isGenerating" class="loading-spinner"/>
                      <svg v-else xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M12 19V5M5 12l7-7 7 7"/>
                      </svg>
                      <template v-if="gen.isGenerating">
                        {{ gen.generationProgress > 0
                          ? `${Math.round(gen.generationProgress * 100)}%${gen.generationEta > 0 ? ` · ${Math.ceil(gen.generationEta)}s` : ''}`
                          : '生成中...' }}
                      </template>
                      <template v-else>生成</template>
                    </button>
                  </div>
                </div>

                <!-- 画布 -->
                <canvas ref="drawingCanvas" class="drawing-canvas" role="img" aria-label="绘画画板"
                  @mousedown="canvas.startDrawing" @mousemove="canvas.draw" @mouseup="canvas.stopDrawing" @mouseleave="canvas.stopDrawing"
                  @touchstart="canvas.startDrawing" @touchmove="canvas.draw" @touchend="canvas.stopDrawing"/>
              </div>
            </div>

            <!-- 右侧：生成结果 -->
            <div class="studio-right">
              <div v-if="gen.generatedImage" class="result-wrapper">
                <div class="result-toolbar">
                  <div class="result-header">
                    <h3>生成结果</h3>
                    <div class="result-actions">
                      <button class="action-btn secondary" @click="gen.downloadGeneratedImage" title="下载">
                        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>
                        </svg>
                      </button>
                      <button class="action-btn" @click="canvas.showEditModal = true" title="二次编辑">
                        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                          <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                        </svg>
                      </button>
                    </div>
                  </div>
                </div>
                <img :src="gen.generatedImage" alt="生成结果" class="result-image" @dblclick="openPreview(gen.generatedImage)" />
              </div>
              <div v-else class="result-placeholder">
                <div class="result-toolbar"><div class="result-header"><h3>生成结果</h3></div></div>
                <div class="placeholder-content">
                  <div class="placeholder-icon">
                    <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                      <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/>
                    </svg>
                  </div>
                  <p class="placeholder-text">生图结果将显示在这里</p>
                  <p class="placeholder-hint">在左侧画板创作后点击生成按钮</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 对话模式 -->
      <ChatMode
        v-else-if="appMode === 'chat'"
        :messages="chat.chatMessages"
        :inputText="chat.chatInput"
        :availableModels="gen.availableModels"
        :selectedModel="gen.selectedModel"
        @update:inputText="chat.chatInput = $event"
        @send="chat.sendChatMessage"
        @preview-image="openPreview"
      />
    </main>

    <!-- 模态框 -->
    <EditModal
      :show="canvas.showEditModal"
      @close="canvas.showEditModal = false"
      @return-drawing="returnToDrawing"
      @adjust-params="canvas.showEditModal = false"
    />
    <ImagePreview :show="showPreview" :image="previewImage" @close="closePreview" />
  </div>
</template>

<script>
export default { name: 'StudioPage' }
</script>

<script setup>
import { onMounted, onBeforeUnmount, reactive, ref, nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
import { aiApi } from '../api'
import AppNavbar from '../components/AppNavbar.vue'
import EditModal from '../components/EditModal.vue'
import ImagePreview from '../components/ImagePreview.vue'
import ChatMode from '../components/ChatMode.vue'
import { useCanvas } from '../composables/useCanvas'
import { useGeneration } from '../composables/useGeneration'
import { useChat } from '../composables/useChat'

const route = useRoute()
const appMode = ref('canvas')

// ── 关键修复：模式切换时 canvas 用 v-if 会卸载/重挂，新 DOM 必须重新初始化
// 否则 buffer 永远停留在初始尺寸，光标/笔触失同步
watch(appMode, async (mode) => {
  if (mode !== 'canvas') return
  // 等 DOM 重挂完成
  await nextTick()
  await new Promise(r => requestAnimationFrame(r))
  rawCanvas.initCanvas()
  rawCanvas.setupResizeObserver()
})

const showPreview = ref(false)
const previewImage = ref('')
const openPreview = (url) => { previewImage.value = url; showPreview.value = true }
const closePreview = () => { showPreview.value = false; previewImage.value = '' }

const rawCanvas = useCanvas()
const rawGen = useGeneration({ aiApi, canvas: rawCanvas })
const rawChat = useChat({ aiApi, gen: rawGen })

const canvas = reactive(rawCanvas)
const gen = reactive(rawGen)
const chat = reactive(rawChat)

const drawingCanvas = rawCanvas.drawingCanvas

// ── "更多"菜单：Teleport 到 body 避开祖先 overflow:hidden，按按钮位置动态浮动 ──
const menuWrapperRef = ref(null)
const menuFloatStyle = ref({})

const updateMenuPosition = () => {
  const el = menuWrapperRef.value
  if (!el) return
  const r = el.getBoundingClientRect()
  // 弹在按钮下方，与按钮左对齐；溢出右侧时改为右对齐
  const menuWidth = 240
  const overflowRight = r.left + menuWidth - window.innerWidth + 16
  const left = overflowRight > 0 ? Math.max(8, r.right - menuWidth) : r.left
  menuFloatStyle.value = {
    position: 'fixed',
    top: `${r.bottom + 8}px`,
    left: `${left}px`,
    zIndex: 100,
  }
}

const onToggleMenu = () => {
  canvas.toggleMenu()
  if (canvas.menuOpen) nextTick(updateMenuPosition)
}

const onDocClick = (e) => {
  if (!canvas.menuOpen) return
  const wrapper = menuWrapperRef.value
  if (wrapper && wrapper.contains(e.target)) return
  // 浮动菜单在 body 上，要按 class 排除
  if (e.target.closest && e.target.closest('.menu-floating')) return
  canvas.menuOpen = false
}

const returnToDrawing = () => { canvas.showEditModal = false; gen.generatedImage = null }

const setDefaultModel = (mode) => {
  gen.selectModel('sd_webui', mode === 'canvas' ? 'sd-controlnet-scribble' : 'sd-txt2img')
}

// 键盘快捷键：Ctrl+Z 撤销 / Ctrl+Y(Shift+Z) 重做 / Ctrl+Enter 生成 / Esc 关闭模态
const onKeydown = (e) => {
  // 输入框内不拦截（textarea/input/select/contenteditable）
  const t = e.target
  const isEditable = t && (
    t.tagName === 'TEXTAREA' ||
    t.tagName === 'INPUT' ||
    t.tagName === 'SELECT' ||
    t.isContentEditable
  )
  const mod = e.ctrlKey || e.metaKey

  if (e.key === 'Escape') {
    if (showPreview.value) { closePreview(); return }
    if (canvas.showEditModal) { canvas.showEditModal = false; return }
    if (canvas.showColorPanel) { canvas.showColorPanel = false; return }
    if (canvas.menuOpen) { canvas.menuOpen = false; return }
    return
  }

  if (isEditable && !(mod && e.key === 'Enter')) return

  if (mod && e.key === 'Enter') {
    e.preventDefault()
    if (!gen.isGenerating && canvas.hasContent && gen.aiReady) {
      gen.generateAncientStyleImage()
    }
    return
  }

  if (appMode.value !== 'canvas') return

  if (mod && (e.key === 'z' || e.key === 'Z')) {
    e.preventDefault()
    if (e.shiftKey) {
      if (canvas.canRedo) canvas.redoDrawing()
    } else {
      if (canvas.canUndo) canvas.undoDrawing()
    }
    return
  }
  if (mod && (e.key === 'y' || e.key === 'Y')) {
    e.preventDefault()
    if (canvas.canRedo) canvas.redoDrawing()
  }
}

onMounted(() => {
  gen.selectedStyle = gen.styles[0]
  rawCanvas.initCanvas()
  rawCanvas.setupResizeObserver()

  // 从首页携带的诗词/描述 prompt
  const initialPrompt = (route.query.prompt || '').trim()
  if (initialPrompt) {
    gen.canvasPrompt = initialPrompt
    appMode.value = 'chat'
    chat.chatInput = initialPrompt
    gen.initAIConfig().then(() => setDefaultModel('chat'))
  } else {
    gen.initAIConfig().then(() => setDefaultModel('canvas'))
  }

  window.addEventListener('keydown', onKeydown)
  // 浮动菜单事件
  window.addEventListener('scroll', updateMenuPosition, true)
  window.addEventListener('resize', updateMenuPosition)
  document.addEventListener('mousedown', onDocClick)
  // 不对 .page-nav 做入场动画 —— navbar 是 App 级常驻组件，闪烁会影响切换体验
})

onBeforeUnmount(() => {
  rawCanvas.cleanupCanvas()
  window.removeEventListener('keydown', onKeydown)
  window.removeEventListener('scroll', updateMenuPosition, true)
  window.removeEventListener('resize', updateMenuPosition)
  document.removeEventListener('mousedown', onDocClick)
})
</script>

<style scoped>
.studio-shell { min-height: 100vh; min-height: 100dvh; position: relative; }

.studio-main {
  position: relative; z-index: 1; min-height: calc(100vh - 60px);
  box-sizing: border-box; max-width: 1600px; margin: 0 auto;
  padding-top: 6.5rem; padding-bottom: 2rem;
}

.mode-switcher {
  display: flex; justify-content: center; gap: 0.5rem; padding: 0.5rem 0 0.4rem;
  flex-wrap: wrap; position: fixed; top: 3.8rem; left: 0; right: 0;
  z-index: var(--z-mode-switcher); background: transparent;
}
.mode-btn {
  display: flex; align-items: center; gap: 0.35rem; padding: 0.45rem 0.9rem;
  background: transparent; border: none; border-radius: var(--radius-md);
  font-size: 0.85rem; font-weight: 500; color: var(--color-text-tertiary);
  cursor: pointer; transition: all var(--transition-base); white-space: nowrap;
}
.mode-btn:hover { background: var(--color-primary-light); color: #17110c; }
.mode-btn.active { background: var(--color-primary-soft); color: var(--color-primary); font-weight: 600; }

.canvas-mode { display: flex; flex-direction: column; min-height: calc(100vh - 60px); }
.main-content { flex: 1; padding: 0.5rem 4rem 2rem; display: flex; flex-direction: column; }

.studio-layout {
  display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  grid-auto-rows: 1fr; gap: 2rem; flex: 1; min-height: 600px;
}
.studio-left, .studio-right { display: flex; flex-direction: column; gap: 0; min-width: 0; overflow: hidden; }

.canvas-wrapper {
  position: relative; border-radius: var(--radius-5xl); overflow: hidden;
  box-shadow: var(--shadow-md); border: 1px solid var(--border-color-strong);
  flex: 1; display: flex; flex-direction: column;
}

/* 工具栏 */
.canvas-toolbar, .result-toolbar {
  display: flex; flex-wrap: wrap; align-items: center; gap: 0.4rem;
  padding: 0.5rem 0.75rem; background: var(--bg-toolbar);
  z-index: 10; min-height: 36px; width: 100%;
}
.brush-tools { display: flex; align-items: center; gap: 0.75rem; flex: 1; }
.tool-group { display: flex; gap: 0.25rem; }
.tool-group.generate-btn-group { margin-left: auto; flex: 0 0 auto; }
.tool-group.generate-btn-group .generate-btn { height: 30px; font-size: 0.8rem; padding: 0 0.8rem; }

.tool-btn {
  width: 30px; height: 30px; display: flex; align-items: center; justify-content: center;
  border-radius: var(--radius-sm); border: 1px solid var(--border-color-strong);
  background: var(--bg-glass); cursor: pointer; transition: all var(--transition-base); color: var(--color-text-secondary);
}
.tool-btn:hover:not(:disabled) { background: var(--bg-ink-wash); border-color: rgba(198, 138, 60, 0.5); }
.tool-btn.active { background: var(--bg-ink-wash); border-color: rgba(198, 138, 60, 0.5); color: var(--color-primary); }
.tool-btn:disabled { opacity: 0.4; cursor: not-allowed; }
.tool-divider { width: 1px; height: 24px; background: var(--border-color-strong); }

/* 颜色选择器 */
.color-picker-wrapper { position: relative; }
.color-preview { width: 30px; height: 30px; border-radius: var(--radius-sm); border: 2px solid rgba(143, 117, 87, 0.2); cursor: pointer; transition: all var(--transition-base); }
.color-preview:hover { transform: scale(1.05); border-color: rgba(198, 138, 60, 0.5); }
.color-panel { position: absolute; top: 100%; left: 0; margin-top: 0.5rem; padding: 0.75rem; background: white; border-radius: var(--radius-xl); border: 1px solid var(--border-color-strong); box-shadow: 0 10px 30px rgba(55,42,27,0.1); z-index: var(--z-dropdown); }
.color-presets { display: grid; grid-template-columns: repeat(8, 1fr); gap: 0.35rem; margin-bottom: 0.75rem; }
.color-option { width: 24px; height: 24px; border-radius: var(--radius-sm); cursor: pointer; transition: all var(--transition-base); border: 2px solid transparent; }
.color-option:hover { transform: scale(1.1); }
.color-custom { display: flex; align-items: center; gap: 0.5rem; padding-top: 0.5rem; border-top: 1px solid rgba(143,117,87,0.1); }
.color-custom input[type="color"] { width: 36px; height: 36px; border: none; border-radius: var(--radius-md); cursor: pointer; }
.color-custom span { font-size: 0.8rem; color: var(--color-text-muted); }

/* 画笔 */
.brush-size-control { display: flex; align-items: center; gap: 0.5rem; }
.brush-size-control label { font-size: 0.8rem; color: var(--color-text-muted); white-space: nowrap; }
.size-slider { width: 60px; height: 3px; -webkit-appearance: none; background: var(--border-color-strong); border-radius: var(--radius-full); outline: none; }
.size-slider::-webkit-slider-thumb { -webkit-appearance: none; width: 16px; height: 16px; border-radius: 50%; background: var(--color-primary); cursor: pointer; }
.size-value { font-size: 0.75rem; color: var(--color-text-accent); font-weight: 500; min-width: 35px; }

/* 画布 */
.drawing-canvas { width: 100%; flex: 1; overflow: hidden; background: var(--bg-canvas); cursor: crosshair; touch-action: none; }

/* 折叠菜单 */
.collapsible-menu { position: relative; display: flex; align-items: center; flex: 0 0 auto; z-index: 15; }
.menu-toggle { padding: 6px 12px; border: 1px solid var(--border-color-strong); border-radius: var(--radius-3xl); background: var(--bg-glass); cursor: pointer; display: flex; align-items: center; gap: 6px; font-size: 14px; transition: all var(--transition-base); color: var(--color-text-secondary); white-space: nowrap; }
.menu-toggle:hover { background: var(--bg-card-solid); border-color: rgba(143, 117, 87, 0.25); }
.menu-content { position: absolute; top: 100%; left: 0; min-width: 220px; margin-top: 0.5rem; background: var(--bg-card-solid); border: 1px solid var(--border-color-strong); border-radius: var(--radius-md); box-shadow: 0 8px 24px rgba(55,42,27,0.12); backdrop-filter: blur(10px); z-index: 50; opacity: 0; visibility: hidden; transform: translateY(-10px); transition: all var(--transition-base); padding: 0.5rem 0; display: flex; flex-direction: column; }
.menu-content.open { opacity: 1; visibility: visible; transform: translateY(0); }
.menu-text { font-size: 0.85rem; font-weight: 500; }

/* 生成按钮 */
.generate-btn {
  height: 40px; padding: 0 1.5rem; border-radius: var(--radius-2xl); border: none;
  background: linear-gradient(135deg, var(--color-primary), var(--color-primary-hover));
  color: #fff; font-size: 0.9rem; font-weight: 600; cursor: pointer;
  display: flex; align-items: center; justify-content: center; gap: 0.5rem;
  transition: all var(--transition-slow); font-family: var(--font-serif);
}
.generate-btn:hover:not(:disabled) { transform: translateY(-2px); box-shadow: var(--shadow-glow); }
.generate-btn:disabled { opacity: 0.6; cursor: not-allowed; transform: none; }

/* 结果面板 */
.result-wrapper {
  border-radius: var(--radius-5xl); overflow: hidden; background: var(--bg-page);
  border: 1px solid var(--border-color); position: relative; flex: 1;
  display: flex; flex-direction: column; justify-content: center; align-items: center;
}
.result-image { max-width: 100%; max-height: 100%; object-fit: contain; }
.result-placeholder {
  border-radius: var(--radius-5xl); overflow: hidden;
  box-shadow: var(--shadow-md); border: 1px solid var(--border-color-strong);
  flex: 1; display: flex; flex-direction: column;
}
.result-header { display: flex; align-items: center; justify-content: space-between; width: 100%; }
.result-header h3 {
  font-size: 1.25rem; font-weight: 600; color: #4a4a4a; margin: 0; line-height: 1;
  font-family: var(--font-serif);
}
.result-actions { display: flex; gap: 0.5rem; }
.action-btn {
  display: inline-flex; align-items: center; gap: 0.5rem; padding: 0.5rem 1rem;
  border: 1px solid var(--color-primary); background: var(--color-primary); color: white;
  border-radius: var(--radius-md); font-size: 0.85rem; cursor: pointer;
  transition: all var(--transition-base);
}
.action-btn:hover { background: var(--color-primary-active); border-color: var(--color-primary-active); transform: translateY(-1px); }
.action-btn.secondary { background: white; color: var(--color-primary); }
.action-btn.secondary:hover { background: #f8f5f0; }

.result-actions .action-btn {
  width: 36px; height: 36px; padding: 0; border-radius: var(--radius-md);
  border: 1px solid var(--border-color-strong); background: var(--bg-glass);
  cursor: pointer; display: flex; align-items: center; justify-content: center;
  transition: all var(--transition-base); color: var(--color-text-secondary);
}
.result-actions .action-btn:hover { background: var(--bg-ink-wash); border-color: rgba(198, 138, 60, 0.5); }

/* 占位 */
.placeholder-content { text-align: center; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 0.5rem; flex: 1; padding: 3rem; }
.placeholder-icon { color: rgba(154, 118, 81, 0.5); }
.placeholder-text { margin: 0; font-size: 1rem; font-family: var(--font-serif); color: #54493f; }
.placeholder-hint { margin: 0; font-size: 0.8rem; color: var(--color-text-hint); }

/* 芯片组件 */
.style-selector { display: flex; gap: 0.3rem; align-items: center; flex: 0 0 auto; }
.style-chip {
  padding: 0.2rem 0.5rem; border: 1px solid var(--border-color-medium);
  border-radius: var(--radius-xl); background: var(--bg-glass-light);
  color: var(--color-text-tertiary); font-size: 0.72rem;
  font-family: var(--font-serif); cursor: pointer; transition: all var(--transition-base); white-space: nowrap;
}
.style-chip:hover { background: var(--color-primary-light); }
.style-chip.active { background: var(--color-primary-medium); border-color: var(--color-primary); color: var(--color-primary); font-weight: 600; }

.prompt-input-group { display: flex; flex: 1 1 160px; min-width: 120px; max-width: 260px; }
.canvas-prompt-input {
  width: 100%; resize: none; padding: 0.3rem 0.5rem;
  border: 1px solid var(--border-color-medium); border-radius: var(--radius-md);
  background: var(--bg-glass); color: var(--color-text-secondary);
  font-size: 0.72rem; font-family: var(--font-serif); line-height: 1.4;
  outline: none; transition: border-color var(--transition-base);
}
.canvas-prompt-input:focus { border-color: var(--border-color-focus); }
.canvas-prompt-input::placeholder { color: var(--color-text-quaternary); }

.param-inline { display: flex; align-items: center; }
.param-select { height: 28px; padding: 0 6px; border-radius: var(--radius-md); border: 1px solid var(--border-color-medium); background: var(--bg-glass); color: var(--color-text-secondary); font-size: 0.72rem; cursor: pointer; outline: none; font-family: var(--font-serif); }
.param-select:focus { border-color: var(--border-color-focus); }

.preset-selector { display: flex; gap: 0.25rem; align-items: center; }
.preset-chip {
  padding: 0.15rem 0.45rem; border: 1px solid var(--border-color-medium);
  border-radius: var(--radius-lg); background: var(--bg-glass-light);
  color: var(--color-text-tertiary); font-size: 0.68rem;
  font-family: var(--font-serif); cursor: pointer; transition: all var(--transition-base); white-space: nowrap;
}
.preset-chip:hover { background: var(--color-primary-light); }
.preset-chip.active { background: var(--color-primary-medium); border-color: var(--color-primary); color: var(--color-primary); font-weight: 600; }

/* 高级参数 */
.advanced-params { padding: 0.4rem 0.5rem; display: flex; flex-direction: column; gap: 0.5rem; }
.param-row { display: flex; flex-direction: column; gap: 0.2rem; }
.param-row label { font-size: 0.72rem; color: var(--color-text-tertiary); display: flex; justify-content: space-between; }
.param-row label span { color: var(--color-primary); font-weight: 600; font-size: 0.7rem; }
.param-slider { width: 100%; height: 3px; -webkit-appearance: none; background: var(--border-color-strong); border-radius: var(--radius-full); outline: none; }
.param-slider::-webkit-slider-thumb { -webkit-appearance: none; width: 14px; height: 14px; border-radius: 50%; background: var(--color-primary); cursor: pointer; }
.param-reset-btn { margin-top: 0.25rem; padding: 0.25rem 0.5rem; border: 1px solid rgba(143,117,87,0.2); border-radius: var(--radius-sm); background: var(--bg-glass-light); color: var(--color-text-muted); font-size: 0.7rem; cursor: pointer; transition: all var(--transition-fast); font-family: var(--font-serif); }
.param-reset-btn:hover { background: var(--color-primary-light); border-color: var(--color-primary); }

/* 只读模型显示（按模式自动锁定，不可点击）*/
.menu-divider { height: 1px; background: rgba(143,117,87,0.1); margin: 0.25rem 0; }
.menu-label { font-size: 0.7rem; color: var(--color-text-accent); padding: 0.3rem 0.5rem 0.1rem; text-transform: uppercase; letter-spacing: 0.05em; }
.model-display-inline {
  display: flex; align-items: center; gap: 0.45rem;
  margin: 0 0.5rem;
  padding: 0.4rem 0.6rem;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  background: var(--bg-glass-light);
  color: var(--color-text-secondary);
  font-size: 0.78rem; font-weight: 500;
  /* 允许文字换行而不是被裁掉 */
  white-space: normal; word-break: break-word; line-height: 1.3;
}
.model-display-inline svg { color: var(--color-primary); flex-shrink: 0; }
.model-display-inline > span { flex: 1; min-width: 0; }

.ai-warning-banner {
  display: flex; align-items: center; gap: 0.4rem;
  padding: 0.5rem 0.85rem; background: rgba(254, 243, 199, 0.92);
  color: #92400e; font-size: 0.78rem; font-weight: 500;
  border-bottom: 1px solid rgba(180, 83, 9, 0.2);
}
.ai-warning-banner svg { flex-shrink: 0; color: #b45309; }

.loading-spinner { width: 20px; height: 20px; border: 3px solid rgba(255,255,255,0.3); border-top-color: #fff; border-radius: 50%; animation: spin 0.8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

/* 响应式 */
@media (max-width: 1024px) {
  .studio-layout { grid-template-columns: 1fr; }
  .studio-left, .studio-right { width: 100%; }
  .result-wrapper, .result-placeholder { padding: 1rem; }
  .result-placeholder { min-height: 300px; }
  .result-actions { flex-direction: column; }
  .action-btn { width: 100%; justify-content: center; }
  .studio-main { padding: 7rem 1.5rem 2rem; }
}
@media (max-width: 768px) {
  .studio-main { padding: 6.5rem 1.5rem 2rem; }
  .mode-switcher { position: relative; top: auto; right: auto; margin-top: 1rem; justify-content: center; }
}
@media (max-width: 720px) {
  .studio-main { padding: 6.5rem 1rem 1.5rem; }
  .canvas-toolbar { flex-wrap: wrap; gap: 0.5rem; }
  .brush-size-control { width: 100%; }
  .size-slider { flex: 1; }
  .result-actions { grid-template-columns: 1fr; }
}
</style>
