import apiClient from './client.js'

export const aiApi = {
  generate(requestData) {
    return apiClient.post('/api/ai/generate', requestData)
  },

  getConfig() {
    return apiClient.get('/api/ai/config')
  },

  getPresets() {
    return apiClient.get('/api/ai/presets')
  },

  getModels() {
    return apiClient.get('/api/ai/models')
  },

  getProgress() {
    return apiClient.get('/api/ai/progress')
  }
}

export default aiApi
