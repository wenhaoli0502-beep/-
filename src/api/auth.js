import apiClient from './client.js'

export const authApi = {
  sendCode(phone) {
    return apiClient.post('/api/auth/send-code', { phone })
  },

  login(credentials) {
    return apiClient.post('/api/auth/login', credentials).then(response => {
      if (response.access_token) {
        apiClient.setToken(response.access_token)
      }
      return response
    })
  },

  register(userData) {
    return apiClient.post('/api/auth/register', userData)
  },

  logout() {
    apiClient.setToken(null)
  },

  getCurrentUser() {
    return apiClient.get('/api/users/me')
  },

  updateAvatar(data) {
    return apiClient.patch('/api/users/me/avatar', data)
  }
}

export default authApi
