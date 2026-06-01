import { nextTick, ref } from 'vue'
import { validateImageFile, compressImage, fileToDataURL } from '../utils'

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
      content: '你好！我是AI图像生成助手。你可以输入文字描述来生成图像，也可以上传一张图片进行风格转换。'
    }
  ])
  const chatInput = ref('')
  const chatHistory = ref(null)
  const lastGeneratedImage = ref(null)
  const isSending = ref(false)
  const uploadedChatImage = ref(null)
  const chatFileInput = ref(null)

  const scrollToBottom = () => {
    nextTick(() => {
      if (chatHistory.value) chatHistory.value.scrollTop = chatHistory.value.scrollHeight
    })
  }

  const triggerUpload = () => {
    if (chatFileInput.value) chatFileInput.value.click()
  }

  const processChatImage = async (file) => {
    const validation = validateImageFile(file)
    if (!validation.valid) { window.$toast?.warning(validation.message); return }
    try {
      const dataUrl = await fileToDataURL(file)
      const compressed = await compressImage(dataUrl, { maxWidth: 1920, maxHeight: 1920, quality: 0.8, format: 'image/jpeg' })
      uploadedChatImage.value = compressed
    } catch {
      window.$toast?.error('图片处理失败，请重试')
    }
  }

  const handleChatUpload = (e) => {
    const file = e.target.files[0]
    if (file) processChatImage(file)
  }

  const removeChatUpload = () => {
    uploadedChatImage.value = null
    if (chatFileInput.value) chatFileInput.value.value = ''
  }

  const sendChatMessage = async () => {
    if (isSending.value) return
    const hasText = chatInput.value.trim()
    const hasImage = uploadedChatImage.value
    if (!hasText && !hasImage) return

    isSending.value = true
    const userText = chatInput.value.trim()
    const userImage = uploadedChatImage.value
    chatInput.value = ''

    // 用户消息
    if (userText) {
      chatMessages.value.push({ id: messageIdCounter++, role: 'user', type: 'text', content: userText })
    }
    if (userImage) {
      chatMessages.value.push({ id: messageIdCounter++, role: 'user', type: 'image', content: userImage })
    }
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
        work_mode: userImage ? 'upload' : 'text'
      }
      // 对话模式：仅当用户明确上传图片时才传 sketch_image，
      // 不传上次生成结果（否则 prompt 会混入"根据草图优化"等误导词）
      const result = await aiApi.generate({
        sketch_image: userImage || null,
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
              sketch_image: userImage || null,
              generated_image: imageUrl,
              style: detectedStyle,
              prompt: userText || '图片风格转换',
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
      // 生成后清除上传的图片
      removeChatUpload()
      scrollToBottom()
    }
  }

  return {
    chatMessages, chatInput, chatHistory, lastGeneratedImage, isSending,
    uploadedChatImage, chatFileInput,
    triggerUpload, handleChatUpload, removeChatUpload, sendChatMessage
  }
}
