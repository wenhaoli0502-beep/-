import API_CONFIG from './config.js'

class ApiClient {
  constructor() {
    this.baseURL = API_CONFIG.baseURL
    this.requestInterceptors = []
    this.responseInterceptors = []
  }

  addRequestInterceptor(fn) {
    this.requestInterceptors.push(fn)
  }

  addResponseInterceptor(fn) {
    this.responseInterceptors.push(fn)
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`
    let config = {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers
      }
    }

    for (const interceptor of this.requestInterceptors) {
      config = await interceptor({ ...config, _url: url })
    }

    // AI 生成请求超时拉长，其余 30s
    const timeout = options.timeout || (endpoint.includes('/ai/') ? 180000 : 30000)
    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), timeout)
    config.signal = controller.signal

    try {
      const response = await fetch(url, config)

      let processedResponse = response
      for (const interceptor of this.responseInterceptors) {
        processedResponse = await interceptor(processedResponse)
      }

      if (!processedResponse.ok) {
        const errorData = await processedResponse.json().catch(() => ({}))

        if (processedResponse.status === 403) {
          throw new Error(errorData.detail || '没有权限访问此资源')
        }
        if (processedResponse.status === 404) {
          throw new Error('请求的资源不存在')
        }
        if (processedResponse.status === 422) {
          throw new Error(errorData.detail || '提交的数据验证失败')
        }
        if (processedResponse.status === 429) {
          throw new Error('请求过于频繁，请稍后再试')
        }
        if (processedResponse.status >= 500) {
          throw new Error('服务器错误，请稍后再试')
        }

        throw new Error(errorData.detail || `请求失败: ${processedResponse.status}`)
      }

      if (processedResponse.status === 204) {
        return null
      }

      return await processedResponse.json()
    } catch (error) {
      if (error.name === 'AbortError') {
        throw new Error('请求超时，请稍后重试')
      }
      if (error.name === 'TypeError' && error.message.includes('fetch')) {
        throw new Error('网络连接失败，请检查网络')
      }
      console.error('API request failed:', error)
      throw error
    } finally {
      clearTimeout(timeoutId)
    }
  }

  get(endpoint, options = {}) {
    return this.request(endpoint, { method: 'GET', ...options })
  }

  post(endpoint, data, options = {}) {
    return this.request(endpoint, { method: 'POST', body: JSON.stringify(data), ...options })
  }

  put(endpoint, data, options = {}) {
    return this.request(endpoint, { method: 'PUT', body: JSON.stringify(data), ...options })
  }

  patch(endpoint, data, options = {}) {
    return this.request(endpoint, { method: 'PATCH', body: JSON.stringify(data), ...options })
  }

  delete(endpoint, options = {}) {
    return this.request(endpoint, { method: 'DELETE', ...options })
  }
}

const apiClient = new ApiClient()

if (import.meta.env.DEV) {
  apiClient.addRequestInterceptor((config) => {
    console.log(`[API Request] ${config.method || 'GET'} ${config._url || ''}`)
    return config
  })

  apiClient.addResponseInterceptor((response) => {
    console.log(`[API Response] ${response.status}`)
    return response
  })
}

export default apiClient
