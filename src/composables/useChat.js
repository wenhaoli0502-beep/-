import { nextTick, ref } from 'vue'

let messageIdCounter = 0

function detectStyleFromText(text) {
  const stylePatterns = [
    { style: 'ink', keywords: ['水墨', '水墨风', '山水画', '写意', '泼墨', '白描', '工笔', '没骨', '墨染', '墨韵', '水乡', '江南', '烟雨', '朦胧', '清雅', '淡雅', '空灵'] },
    { style: 'classical', keywords: ['古典', '古风', '宫廷', '仕女', '青绿山水', '金碧', '长卷', '敦煌', '飞天', '汉服', '唐风', '宋韵', '仕女图', '簪花', '华美', '锦绣'] },
    { style: 'modern', keywords: ['现代', '现代化', '当代', '简约', '扁平', '设计感', '几何', '海报', '拼贴', '插画', '扁平化', '创意'] },
    { style: 'abstract', keywords: ['抽象', '意象', '意境', '禅意', '空灵', '留白', '极简', '禅', '氛围', '情绪', '飘渺', '虚化'] }
  ]
  for (const { style, keywords } of stylePatterns) {
    for (const kw of keywords) {
      if (text.includes(kw)) return style
    }
  }
  return 'ink'
}

export function useChat({ aiApi, gen, historyApi, isAuthenticated }) {
  const chatMessages = ref([
    {
      id: messageIdCounter++,
      role: 'assistant', type: 'text',
      content: '你好！我是 AI 图像生成助手。输入文字描述或一句诗，我帮你生成画面。'
    }
  ])
  const chatInput = ref('')
  const chatHistory = ref(null)
  const lastGeneratedImage = ref(null)
  const isSending = ref(false)

  const scrollToBottom = () => {
    nextTick(() => {
      if (chatHistory.value) chatHistory.value.scrollTop = chatHistory.value.scrollHeight
    })
  }

  const sendChatMessage = async () => {
    if (isSending.value) return
    const userText = chatInput.value.trim()
    if (!userText) return

    isSending.value = true
    chatInput.value = ''

    // 用户消息
    chatMessages.value.push({ id: messageIdCounter++, role: 'user', type: 'text', content: userText })
    scrollToBottom()

    // 助手占位
    const aiMsgId = messageIdCounter++
    chatMessages.value.push({ id: aiMsgId, role: 'assistant', type: 'text', content: '', status: '生成中...' })
    scrollToBottom()

    try {
      const detectedStyle = detectStyleFromText(userText)
      const effParams = gen.getEffectiveParams ? gen.getEffectiveParams() : { steps: 30, cfg: 7.5, denoising: 0.75 }
      const genParams = {
        ...effParams,
        resolution: gen.getSelectedResolution ? gen.getSelectedResolution() : '1024x1024',
        model: gen.selectedModel.value,
        quality: gen.selectedQuality.value,
        work_mode: 'text'
      }
      const result = await aiApi.generate({
        sketch_image: null,
        prompt: userText,
        style: detectedStyle,
        params: genParams
      })

      if (result?.success && result?.image) {
        const imageUrl = result.image.startsWith('data:') ? result.image : `data:image/png;base64,${result.image}`
        lastGeneratedImage.value = imageUrl
        // 替换占位消息
        const idx = chatMessages.value.findIndex(m => m.id === aiMsgId)
        if (idx >= 0) chatMessages.value[idx] = { id: aiMsgId, role: 'assistant', type: 'image', content: imageUrl }
        // 保存到历史记录
        if (isAuthenticated?.value && historyApi) {
          try {
            await historyApi.createRecord({
              title: `对话创作 - ${new Date().toLocaleString('zh-CN')}`,
              sketch_image: null,
              generated_image: imageUrl,
              style: detectedStyle,
              prompt: userText,
              params: JSON.stringify(genParams),
              is_drawing: false
            })
          } catch (e) { console.error('保存对话历史失败:', e) }
        }
      } else {
        const idx = chatMessages.value.findIndex(m => m.id === aiMsgId)
        if (idx >= 0) chatMessages.value[idx] = { id: aiMsgId, role: 'assistant', type: 'text', content: '生成失败，请重试' }
      }
    } catch (error) {
      const idx = chatMessages.value.findIndex(m => m.id === aiMsgId)
      if (idx >= 0) chatMessages.value[idx] = { id: aiMsgId, role: 'assistant', type: 'text', content: `生成失败：${gen.extractErrorMessage(error)}` }
    } finally {
      isSending.value = false
      scrollToBottom()
    }
  }

  return {
    chatMessages, chatInput, chatHistory, lastGeneratedImage, isSending,
    sendChatMessage
  }
}
