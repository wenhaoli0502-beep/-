import API_CONFIG from './config.js'

class ApiClient {
  constructor() {
    this.baseURL = API_CONFIG.baseURL
    this.token = localStorage.getItem('access_token')
    this.requestInterceptors = []
    this.responseInterceptors = []
    this.isRefreshing = false
    this.refreshSubscribers = []
  }

  // 添加请求拦截器
  addRequestInterceptor(fn) {
    this.requestInterceptors.push(fn)
  }

  // 添加响应拦截器
  addResponseInterceptor(fn) {
    this.responseInterceptors.push(fn)
  }

  setToken(token) {
    this.token = token
    if (token) {
      localStorage.setItem('access_token', token)
    } else {
      localStorage.removeItem('access_token')
    }
  }

  getToken() {
    return this.token || localStorage.getItem('access_token')
  }

  // 订阅刷新 token
  subscribeToRefresh(callback) {
    this.refreshSubscribers.push(callback)
  }

  // 通知所有订阅者
  notifySubscribers(isSuccess, token) {
    this.refreshSubscribers.forEach(callback => callback(isSuccess, token))
    this.refreshSubscribers = []
  }

  // 处理请求
  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`
    let config = {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers
      }
    }

    const token = this.getToken()
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }

    // 执行请求拦截器
    for (const interceptor of this.requestInterceptors) {
      config = await interceptor({ ...config, _url: url })
    }

    // 设置超时控制 - AI 生成请求设置更长的超时
    const timeout = options.timeout || (endpoint.includes('/ai/') ? 180000 : 30000)
    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), timeout)

    config.signal = controller.signal

    try {
      const response = await fetch(url, config)

      // 执行响应拦截器
      let processedResponse = response
      for (const interceptor of this.responseInterceptors) {
        processedResponse = await interceptor(processedResponse)
      }

      if (!processedResponse.ok) {
        const errorData = await processedResponse.json().catch(() => ({}))

        // 处理 401 未授权错误
        if (processedResponse.status === 401) {
          this.handleUnauthorized(endpoint, options)
          throw new Error('未授权，请重新登录')
        }

        // 处理 403 禁止访问
        if (processedResponse.status === 403) {
          throw new Error(errorData.detail || '没有权限访问此资源')
        }

        // 处理 404 未找到
        if (processedResponse.status === 404) {
          throw new Error('请求的资源不存在')
        }

        // 处理 422 验证错误
        if (processedResponse.status === 422) {
          throw new Error(errorData.detail || '提交的数据验证失败')
        }

        // 处理 429 请求过多
        if (processedResponse.status === 429) {
          throw new Error('请求过于频繁，请稍后再试')
        }

        // 处理 500+ 服务器错误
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
      // 统一错误处理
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

  // 注册未授权回调
  onUnauthorized(callback) {
    this._onUnauthorized = callback
  }

  // 处理未授权错误
  handleUnauthorized(endpoint, options) {
    this.setToken(null)
    window.dispatchEvent(new CustomEvent('auth:logout'))
    if (typeof this._onUnauthorized === 'function') {
      this._onUnauthorized()
    } else if (window.location.pathname !== '/') {
      window.location.href = '/'
    }
  }

  get(endpoint, options = {}) {
    return this.request(endpoint, {
      method: 'GET',
      ...options
    })
  }

  post(endpoint, data, options = {}) {
    return this.request(endpoint, {
      method: 'POST',
      body: JSON.stringify(data),
      ...options
    })
  }

  put(endpoint, data, options = {}) {
    return this.request(endpoint, {
      method: 'PUT',
      body: JSON.stringify(data),
      ...options
    })
  }

  patch(endpoint, data, options = {}) {
    return this.request(endpoint, {
      method: 'PATCH',
      body: JSON.stringify(data),
      ...options
    })
  }

  delete(endpoint, options = {}) {
    return this.request(endpoint, {
      method: 'DELETE',
      ...options
    })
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
