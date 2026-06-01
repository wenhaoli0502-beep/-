/**
 * 图片处理工具函数
 */

// 允许的图片类型
const ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
const MAX_FILE_SIZE = 5 * 1024 * 1024 // 5MB

/**
 * 验证图片文件
 * @param {File} file - 上传的文件
 * @returns {{valid: boolean, message: string}}
 */
export function validateImageFile(file) {
  if (!file) {
    return { valid: false, message: '请选择一个文件' }
  }
  
  if (!ALLOWED_IMAGE_TYPES.includes(file.type)) {
    return { 
      valid: false, 
      message: '仅支持 JPG、PNG、GIF、WebP 格式的图片' 
    }
  }
  
  if (file.size > MAX_FILE_SIZE) {
    return { 
      valid: false, 
      message: `图片大小不能超过 ${formatFileSize(MAX_FILE_SIZE)}` 
    }
  }
  
  return { valid: true, message: '' }
}

/**
 * 格式化文件大小
 */
export function formatFileSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

/**
 * 压缩图片
 * @param {File|string} imageSource - 图片文件或 dataURL
 * @param {object} options - 压缩选项
 * @returns {Promise<string>} - 压缩后的 dataURL
 */
export async function compressImage(imageSource, options = {}) {
  const {
    maxWidth = 1920,
    maxHeight = 1920,
    quality = 0.8,
    format = 'image/jpeg'
  } = options
  
  return new Promise((resolve, reject) => {
    const img = new Image()
    
    img.onload = () => {
      const canvas = document.createElement('canvas')
      let { width, height } = img
      
      // 计算缩放尺寸
      if (width > maxWidth || height > maxHeight) {
        const ratio = Math.min(maxWidth / width, maxHeight / height)
        width = Math.floor(width * ratio)
        height = Math.floor(height * ratio)
      }
      
      canvas.width = width
      canvas.height = height
      
      const ctx = canvas.getContext('2d')
      ctx.drawImage(img, 0, 0, width, height)
      
      try {
        const compressedDataUrl = canvas.toDataURL(format, quality)
        resolve(compressedDataUrl)
      } catch (error) {
        reject(new Error('图片压缩失败'))
      }
    }
    
    img.onerror = () => reject(new Error('图片加载失败'))
    
    if (typeof imageSource === 'string') {
      img.src = imageSource
    } else {
      img.src = URL.createObjectURL(imageSource)
    }
  })
}

/**
 * 将 file 转换为 dataURL
 */
export function fileToDataURL(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = (e) => resolve(e.target.result)
    reader.onerror = () => reject(new Error('文件读取失败'))
    reader.readAsDataURL(file)
  })
}
