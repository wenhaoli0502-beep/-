import apiClient from './client.js'

const historyApi = {
  async createRecord(data) {
    return apiClient.post('/api/history', data)
  },
  
  async getRecords(params = {}) {
    const queryParams = new URLSearchParams()
    if (params.skip !== undefined) queryParams.append('skip', params.skip)
    if (params.limit !== undefined) queryParams.append('limit', params.limit)
    if (params.style) queryParams.append('style', params.style)
    if (params.keyword) queryParams.append('keyword', params.keyword)
    if (params.dateFrom) queryParams.append('date_from', params.dateFrom)
    if (params.dateTo) queryParams.append('date_to', params.dateTo)

    const queryString = queryParams.toString()
    const url = queryString ? `/api/history?${queryString}` : '/api/history'
    return apiClient.get(url)
  },
  
  async getRecord(id) {
    return apiClient.get(`/api/history/${id}`)
  },
  
  async deleteRecord(id) {
    return apiClient.delete(`/api/history/${id}`)
  },
  
  async getStatistics() {
    return apiClient.get('/api/history/statistics/summary')
  }
}

export default historyApi