import apiClient from './client'

export const galleryApi = {
  async getPoems(params = {}) {
    const query = new URLSearchParams()
    if (params.skip !== undefined) query.set('skip', params.skip)
    if (params.limit !== undefined) query.set('limit', params.limit)
    if (params.author) query.set('author', params.author)
    if (params.style) query.set('style', params.style)
    if (params.mood) query.set('mood', params.mood)
    if (params.search) query.set('search', params.search)

    const qs = query.toString()
    return apiClient.get(`/gallery/poems${qs ? '?' + qs : ''}`)
  },

  async getPoem(id) {
    return apiClient.get(`/gallery/poems/${id}`)
  },

  async likePoem(id) {
    return apiClient.post(`/gallery/poems/${id}/like`)
  },

  async collectPoem(id) {
    return apiClient.post(`/gallery/poems/${id}/collect`)
  },

  async getStats() {
    return apiClient.get('/gallery/stats')
  }
}

export default galleryApi
