<template>
  <div class="learning-shell">
    <div class="learning-overlay" />

    <AppNavbar />

    <main class="learning-main">
      <section class="hero-copy">
        <p class="hero-kicker">学习路径</p>
        <h1 class="hero-title">通过图像理解诗句中的意象</h1>
        <p class="hero-subtitle">跟随诗句、关键意象与画面示例，一步步建立从文字到视觉的联想能力</p>
      </section>

      <section class="stats-overview">
        <div class="stat-card" v-for="s in stats" :key="s.label">
          <div class="stat-icon" v-html="s.icon"></div>
          <div class="stat-info"><strong>{{ s.value }}</strong><span>{{ s.label }}</span></div>
        </div>
      </section>

      <div v-if="poem" class="learning-grid">
        <section class="panel poem-panel">
          <div class="panel-header">
            <div>
              <p class="panel-tag">诗句聚焦</p>
              <h2 class="poem-title">{{ poem.title }}</h2>
              <p class="poem-author">{{ poem.author }}</p>
            </div>
            <div class="nav-controls">
              <button class="nav-btn" @click="changePoem('prev')">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 18 9 12 15 6"></polyline></svg>
                上一首
              </button>
              <span class="poem-counter">{{ currentPoemIndex + 1 }} / {{ poems.length }}</span>
              <button class="nav-btn" @click="changePoem('next')">
                下一首
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"></polyline></svg>
              </button>
            </div>
          </div>

          <div class="poem-lines">
            <p v-for="(line, idx) in poem.lines" :key="idx" class="poem-line" :class="{ highlight: highlightedLine === idx }" @click="highlightLine(idx)">{{ line }}</p>
          </div>

          <div class="reading-tip">
            <p class="tip-label">阅读提示</p>
            <p class="tip-text">{{ poem.translation }}</p>
          </div>

          <div class="poem-analysis">
            <p class="analysis-label">意象分析</p>
            <div class="analysis-list">
              <div v-for="item in poem.analysis" :key="item.term" class="analysis-item">
                <span class="analysis-term">{{ item.term }}</span>
                <span class="analysis-desc">{{ item.description }}</span>
              </div>
            </div>
          </div>
        </section>

        <section class="panel visual-panel">
          <div class="panel-header">
            <div>
              <p class="panel-tag">意象学习</p>
              <h2>{{ selectedImagery.title }}</h2>
            </div>
            <span class="imagery-badge">{{ selectedImagery.description }}</span>
          </div>

          <div class="image-container" @click="showImageModal = true">
            <img :src="selectedImagery.image" :alt="selectedImagery.title" class="imagery-image" referrerpolicy="no-referrer" />
            <div class="image-overlay">
              <span class="zoom-hint">
                <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line><line x1="11" y1="8" x2="11" y2="14"></line><line x1="8" y1="11" x2="14" y2="11"></line></svg>
                查看大图
              </span>
            </div>
          </div>

          <div class="imagery-selector">
            <button v-for="item in poem.imageryItems" :key="item.id" class="imagery-btn" :class="{ active: selectedImagery.id === item.id }" @click="selectedImagery = item">
              <strong>{{ item.title }}</strong>
              <span>{{ item.description }}</span>
            </button>
          </div>

          <div class="imagery-details">
            <h4>视觉元素解析</h4>
            <div class="detail-tags">
              <span v-for="tag in selectedImagery.tags" :key="tag" class="detail-tag">{{ tag }}</span>
            </div>
            <p class="detail-description">{{ selectedImagery.detailDescription }}</p>
          </div>
        </section>

        <aside class="panel study-panel">
          <div class="quiz-section">
            <p class="panel-tag">快速测验</p>
            <h2 class="quiz-question">{{ poem.quizQuestion }}</h2>
            <div class="quiz-options">
              <label v-for="option in poem.quizOptions" :key="option" class="quiz-option" :class="{ correct: showAnswer && option === poem.correctAnswer, incorrect: showAnswer && option === quizAnswer && option !== poem.correctAnswer }">
                <input type="radio" :value="option" v-model="quizAnswer" :disabled="showAnswer" />
                <span>{{ option }}</span>
              </label>
            </div>
            <Transition name="feedback-slide">
              <div v-if="showAnswer" class="quiz-feedback">
                <p class="feedback-text" :class="quizAnswer === poem.correctAnswer ? 'correct' : 'incorrect'">
                  {{ quizAnswer === poem.correctAnswer ? '✓ 回答正确！' : '✗ 正确答案是：' + poem.correctAnswer }}
                </p>
                <p class="explanation-text">{{ poem.explanation }}</p>
              </div>
            </Transition>
            <button class="primary-btn" @click="checkAnswer" :disabled="showAnswer || !quizAnswer">检查答案</button>
          </div>

          <div class="reflection-section">
            <p class="panel-tag">学习笔记</p>
            <h2 class="reflection-title">记录你的理解</h2>
            <textarea v-model="studentComment" class="comment-input" placeholder="描述这首诗适合怎样的色调、空间感或镜头距离..." />
            <div class="action-row">
              <button class="primary-btn" @click="saveNote" :disabled="!studentComment.trim()">保存笔记</button>
              <button class="ghost-btn" @click="shareNote" :disabled="!studentComment.trim()">分享笔记</button>
            </div>
          </div>
        </aside>
      </div>
    </main>

    <Teleport to="body">
      <Transition name="modal-fade">
        <div v-if="showImageModal" class="image-modal" @click="showImageModal = false">
          <div class="modal-content" @click.stop>
            <button class="modal-close" @click="showImageModal = false">
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
            </button>
            <img :src="selectedImagery.image" :alt="selectedImagery.title" class="modal-image" />
            <div class="modal-info"><h3>{{ selectedImagery.title }}</h3><p>{{ selectedImagery.description }}</p></div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { gsap } from 'gsap'
import AppNavbar from '../components/AppNavbar.vue'
import { learningApi } from '../api'

const poems = ref([])
const currentPoemIndex = ref(0)
const poem = ref(null)
const selectedImagery = ref(null)
const quizAnswer = ref('')
const showAnswer = ref(false)
const studentComment = ref('')
const highlightedLine = ref(-1)
const showImageModal = ref(false)

const completedCourses = ref(2)
const accuracy = ref(85)
const studyTime = ref(12)
const achievements = ref(5)

const stats = computed(() => [
  { icon: '<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>', value: `${completedCourses.value}/${poems.value.length}`, label: '已完成课程' },
  { icon: '<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>', value: `${accuracy.value}%`, label: '答题正确率' },
  { icon: '<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>', value: `${studyTime.value}h`, label: '学习时长' },
  { icon: '<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#c68a3c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5C7 4 8 7 8 7"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5C17 4 16 7 16 7"/><path d="M4 22h16"/><path d="M10 22V8c0-2 2-4 2-4s2 2 2 4v14"/></svg>', value: achievements.value, label: '获得成就' }
])

const changePoem = (dir) => {
  const len = poems.value.length
  if (!len) return
  currentPoemIndex.value = dir === 'next' ? (currentPoemIndex.value + 1) % len : (currentPoemIndex.value - 1 + len) % len
  poem.value = poems.value[currentPoemIndex.value]
  quizAnswer.value = ''; showAnswer.value = false; studentComment.value = ''; highlightedLine.value = -1
}

const checkAnswer = () => {
  showAnswer.value = true
  if (quizAnswer.value === poem.value.correctAnswer) accuracy.value = Math.min(100, accuracy.value + 2)
}
const highlightLine = (idx) => { highlightedLine.value = idx }
const saveNote = () => { window.$toast?.success('笔记已保存！'); studentComment.value = '' }
const shareNote = () => { window.$toast?.success('笔记已分享到学习社区！') }

watch(poem, (p) => { if (p) selectedImagery.value = p.imageryItems[0] ?? null })

onMounted(async () => {
  try {
    poems.value = await learningApi.getPoems()
    if (poems.value.length) {
      poem.value = poems.value[0]
      selectedImagery.value = poem.value.imageryItems[0] ?? null
    }
  } catch (e) {
    console.warn('[Learning] 加载诗词失败，使用空列表', e)
  }

  gsap.timeline({ defaults: { ease: 'power3.out', duration: 0.7 } })
    .fromTo('.hero-copy', { y: 28, opacity: 0 }, { y: 0, opacity: 1 })
    .fromTo('.stats-overview', { y: 24, opacity: 0 }, { y: 0, opacity: 1 }, '-=0.35')
    .fromTo('.poem-panel', { x: -24, opacity: 0 }, { x: 0, opacity: 1 }, '-=0.35')
    .fromTo('.visual-panel', { y: 24, opacity: 0 }, { y: 0, opacity: 1 }, '-=0.45')
    .fromTo('.study-panel', { x: 24, opacity: 0 }, { x: 0, opacity: 1 }, '-=0.45')
})
</script>

<style scoped>
.learning-shell { min-height: 100vh; min-height: 100dvh; position: relative; overflow-x: hidden; }
.learning-overlay { position: fixed; inset: 0; background: linear-gradient(180deg, rgba(255,251,246,0.18), rgba(255,251,246,0.4)), radial-gradient(circle at 18% 18%, rgba(205,150,86,0.15), transparent 20%); pointer-events: none; z-index: 0; }
.learning-main { position: relative; z-index: 1; width: min(1400px, calc(100% - 2rem)); margin: 0 auto; padding: 7rem 0 4rem; }

.hero-copy { text-align: center; margin-bottom: 2.5rem; }
.hero-kicker { font-size: 0.8rem; color: #9a7651; text-transform: uppercase; letter-spacing: 0.25em; margin-bottom: 0.5rem; }
.hero-title { font-size: 2.4rem; color: #1f1914; margin-bottom: 0.75rem; font-weight: 700; font-family: 'Noto Serif SC', serif; }
.hero-subtitle { font-size: 1rem; color: #5b534b; max-width: 600px; margin: 0 auto; line-height: 1.7; }

.stats-overview { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; margin-bottom: 2rem; }
.stat-card { display: flex; align-items: center; gap: 1rem; padding: 1.25rem; background: rgba(255,252,248,0.82); border-radius: 16px; border: 1px solid rgba(180,140,100,0.1); backdrop-filter: blur(12px); transition: all 0.3s ease; box-shadow: 0 4px 20px rgba(82,62,40,0.03); }
.stat-card:hover { transform: translateY(-4px); box-shadow: 0 12px 32px rgba(82,62,40,0.08); }
.stat-icon { display: flex; align-items: center; justify-content: center; }
.stat-icon :deep(svg) { display: block; }
.stat-info { display: flex; flex-direction: column; }
.stat-info strong { font-size: 1.4rem; color: #1f1914; }
.stat-info span { font-size: 0.85rem; color: #8b7a68; }

.learning-grid { display: grid; grid-template-columns: 1fr 1.2fr 1fr; gap: 1.5rem; margin-bottom: 2rem; }
@media (max-width: 1024px) { .learning-grid { grid-template-columns: 1fr 1fr; } }
@media (max-width: 768px) { .learning-grid { grid-template-columns: 1fr; } }

.panel { background: rgba(255,252,248,0.82); border-radius: 20px; padding: 1.75rem; border: 1px solid rgba(180,140,100,0.1); box-shadow: 0 4px 24px rgba(82,62,40,0.04); backdrop-filter: blur(14px); height: fit-content; transition: all 0.3s ease; }
.panel-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1.5rem; gap: 1rem; flex-wrap: wrap; }
.panel-tag { font-size: 0.75rem; color: #c68a3c; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 0.25rem; }
.panel h2 { font-size: 1.25rem; color: #1f1914; font-weight: 700; }
.poem-title { font-size: 1.6rem !important; font-family: "STKaiti","KaiTi",serif; }
.poem-author { font-size: 0.95rem; color: #8b7a68; margin-top: 0.25rem; }

.nav-controls { display: flex; align-items: center; gap: 0.75rem; flex-wrap: wrap; }
.nav-btn { display: flex; align-items: center; gap: 0.35rem; padding: 0.5rem 0.85rem; background: rgba(180,140,100,0.08); border: 1px solid rgba(180,140,100,0.18); border-radius: 10px; color: #6b5a48; font-size: 0.85rem; cursor: pointer; transition: all 0.25s ease; }
.nav-btn:hover { background: rgba(180,140,100,0.18); border-color: #c68a3c; transform: translateY(-1px); }
.poem-counter { font-size: 0.85rem; color: #8b7a68; }

.poem-lines { margin-bottom: 1.5rem; }
.poem-line { font-size: 1.3rem; line-height: 2; color: #3d3428; cursor: pointer; padding: 0.25rem 0.5rem; border-radius: 4px; transition: all 0.2s ease; font-family: "STKaiti","KaiTi",serif; }
.poem-line:hover, .poem-line.highlight { background: rgba(201,166,122,0.2); color: #c68a3c; }

.reading-tip { padding: 1rem 1.25rem; background: rgba(201,166,122,0.08); border-left: 3px solid #c68a3c; border-radius: 0 10px 10px 0; margin-bottom: 1.5rem; }
.tip-label { font-size: 0.75rem; color: #c68a3c; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 0.35rem; }
.tip-text { font-size: 0.95rem; color: #6b5a48; line-height: 1.6; }

.poem-analysis { margin-top: 1.5rem; }
.analysis-label { font-size: 0.85rem; color: #4a3f35; font-weight: 600; margin-bottom: 0.75rem; }
.analysis-list { display: flex; flex-direction: column; gap: 0.6rem; }
.analysis-item { display: flex; gap: 0.75rem; padding: 0.6rem 0.85rem; background: rgba(180,140,100,0.06); border-radius: 10px; transition: background 0.2s ease; }
.analysis-item:hover { background: rgba(180,140,100,0.12); }
.analysis-term { font-weight: 600; color: #8b6c52; min-width: 60px; }
.analysis-desc { font-size: 0.9rem; color: #6b5a48; line-height: 1.5; }

.imagery-badge { display: inline-block; padding: 0.35rem 0.75rem; background: rgba(201,166,122,0.2); color: #a68058; border-radius: 20px; font-size: 0.8rem; margin-top: 0.5rem; }
.image-container { position: relative; margin-bottom: 1.25rem; border-radius: 16px; overflow: hidden; cursor: pointer; box-shadow: 0 4px 16px rgba(82,62,40,0.06); }
.imagery-image { width: 100%; height: 240px; object-fit: cover; display: block; transition: transform 0.4s ease; }
.image-container:hover .imagery-image { transform: scale(1.05); }
.image-overlay { position: absolute; inset: 0; background: rgba(0,0,0,0.35); display: flex; align-items: center; justify-content: center; opacity: 0; transition: opacity 0.3s ease; }
.image-container:hover .image-overlay { opacity: 1; }
.zoom-hint { display: flex; align-items: center; gap: 0.5rem; color: #fff; font-size: 0.9rem; font-weight: 600; }

.imagery-selector { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.6rem; margin-bottom: 1.25rem; }
.imagery-btn { display: flex; flex-direction: column; align-items: center; padding: 0.85rem 0.5rem; background: rgba(180,140,100,0.06); border: 2px solid transparent; border-radius: 12px; cursor: pointer; transition: all 0.25s ease; text-align: center; }
.imagery-btn:hover { background: rgba(180,140,100,0.14); border-color: rgba(180,140,100,0.25); transform: translateY(-2px); }
.imagery-btn.active { background: rgba(201,166,122,0.18); border-color: #c68a3c; box-shadow: 0 4px 12px rgba(166,128,88,0.1); }
.imagery-btn strong { font-size: 0.9rem; color: #4a3f35; margin-bottom: 0.2rem; }
.imagery-btn span { font-size: 0.75rem; color: #8b7a68; }

.imagery-details h4 { font-size: 0.95rem; color: #4a3f35; margin-bottom: 0.75rem; }
.detail-tags { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.75rem; }
.detail-tag { padding: 0.35rem 0.75rem; background: rgba(198,138,60,0.1); color: #8b6c52; border-radius: 20px; font-size: 0.8rem; font-weight: 500; }
.detail-description { font-size: 0.9rem; color: #6b5a48; line-height: 1.7; }

.quiz-section, .reflection-section { margin-bottom: 1.5rem; }
.quiz-section:last-child, .reflection-section:last-child { margin-bottom: 0; }
.quiz-question { font-size: 1.05rem !important; color: #3d3428 !important; margin-bottom: 1rem; line-height: 1.6; }
.quiz-options { display: flex; flex-direction: column; gap: 0.6rem; margin-bottom: 1rem; }
.quiz-option { display: flex; align-items: center; gap: 0.6rem; padding: 0.85rem; background: rgba(180,140,100,0.06); border: 2px solid transparent; border-radius: 12px; cursor: pointer; transition: all 0.25s ease; }
.quiz-option:hover:not(:has(input:disabled)) { background: rgba(180,140,100,0.14); border-color: rgba(180,140,100,0.22); transform: translateX(4px); }
.quiz-option.correct { background: rgba(76,175,80,0.12); border-color: #4caf50; }
.quiz-option.incorrect { background: rgba(244,67,54,0.08); border-color: #f44336; }
.quiz-option input { width: 18px; height: 18px; accent-color: #c68a3c; }
.quiz-option span { font-size: 0.9rem; color: #4a3f35; }

.quiz-feedback { margin-top: 0.75rem; }
.feedback-text { padding: 0.75rem; border-radius: 8px; font-size: 0.9rem; margin-bottom: 0.5rem; }
.feedback-text.correct { background: rgba(76,175,80,0.12); color: #2e7d32; }
.feedback-text.incorrect { background: rgba(244,67,54,0.08); color: #c62828; }
.explanation-text { font-size: 0.85rem; color: #6b5a48; line-height: 1.6; padding: 0.75rem; background: rgba(180,140,100,0.08); border-radius: 8px; }
.feedback-slide-enter-active { animation: slideDown 0.3s ease; }
.feedback-slide-leave-active { animation: slideDown 0.2s ease reverse; }
@keyframes slideDown { from { opacity: 0; transform: translateY(-8px); } to { opacity: 1; transform: translateY(0); } }

.primary-btn { padding: 0.75rem 1.5rem; background: linear-gradient(135deg, #c68a3c, #b57d35); color: #fff; border: none; border-radius: 10px; font-size: 0.9rem; font-weight: 600; cursor: pointer; transition: all 0.25s ease; }
.primary-btn:hover:not(:disabled) { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(198,138,60,0.4); }
.primary-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.ghost-btn { padding: 0.75rem 1.5rem; background: transparent; color: #8b6c52; border: 1px solid rgba(180,140,100,0.25); border-radius: 10px; font-size: 0.9rem; font-weight: 600; cursor: pointer; transition: all 0.25s ease; }
.ghost-btn:hover:not(:disabled) { background: rgba(180,140,100,0.1); border-color: #c68a3c; transform: translateY(-2px); }
.ghost-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.reflection-title { font-size: 1.05rem !important; margin-bottom: 0.75rem; }
.comment-input { width: 100%; min-height: 80px; padding: 0.85rem; border: 1px solid rgba(180,140,100,0.2); border-radius: 12px; font-size: 0.9rem; color: #4a3f35; resize: vertical; margin-bottom: 0.85rem; transition: border-color 0.2s ease; font-family: inherit; background: rgba(255,255,255,0.7); }
.comment-input:focus { outline: none; border-color: #c68a3c; }
.comment-input::placeholder { color: #a89888; }
.action-row { display: flex; gap: 0.75rem; }

.image-modal { position: fixed; inset: 0; z-index: 1000; background: rgba(0,0,0,0.85); display: flex; align-items: center; justify-content: center; padding: 2rem; }
.modal-content { position: relative; max-width: 90vw; max-height: 90vh; background: #fff; border-radius: 16px; overflow: hidden; }
.modal-close { position: absolute; top: 1rem; right: 1rem; z-index: 10; width: 40px; height: 40px; display: flex; align-items: center; justify-content: center; background: rgba(255,255,255,0.9); border: none; border-radius: 50%; cursor: pointer; transition: all 0.2s ease; color: #4a3f35; }
.modal-close:hover { background: #fff; transform: scale(1.1); }
.modal-image { max-width: 100%; max-height: 80vh; display: block; }
.modal-info { padding: 1.25rem; }
.modal-info h3 { font-size: 1.25rem; color: #1f1914; margin-bottom: 0.35rem; }
.modal-info p { font-size: 0.9rem; color: #6b5a48; }
.modal-fade-enter-active { animation: fadeIn 0.3s ease; }
.modal-fade-leave-active { animation: fadeIn 0.3s ease reverse; }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

@media (max-width: 768px) {
  .hero-title { font-size: 1.75rem; }
  .stats-overview { grid-template-columns: repeat(2, 1fr); }
  .imagery-selector { grid-template-columns: repeat(2, 1fr); }
  .poem-line { font-size: 1.1rem; }
  .action-row { flex-direction: column; }
}
</style>
