import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi, apiClient } from '../api'

export const useUserStore = defineStore('user', () => {
  // ── 状态 ──
  const user = ref(null)
  const isLoading = ref(false)
  const error = ref(null)

  // ── 计算属性 ──
  const isAuthenticated = computed(() => !!user.value)

  // ── 操作 ──
  async function login(credentials) {
    isLoading.value = true
    error.value = null
    try {
      const response = await authApi.login(credentials)
      await fetchCurrentUser()
      return response
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      isLoading.value = false
    }
  }

  async function register(userData) {
    isLoading.value = true
    error.value = null
    try {
      const response = await authApi.register(userData)
      return response
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      isLoading.value = false
    }
  }

  async function updateAvatar(avatar) {
    isLoading.value = true
    error.value = null
    try {
      const updatedUser = await authApi.updateAvatar({ avatar })
      user.value = updatedUser
      return updatedUser
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      isLoading.value = false
    }
  }

  function logout() {
    authApi.logout()
    user.value = null
    error.value = null
  }

  async function fetchCurrentUser() {
    try {
      const currentUser = await authApi.getCurrentUser()
      user.value = currentUser
      return currentUser
    } catch {
      logout()
      throw new Error('获取用户信息失败')
    }
  }

  async function checkAuth() {
    const token = apiClient.getToken()
    if (token) {
      try {
        await fetchCurrentUser()
      } catch {
        logout()
      }
    }
  }

  return {
    // state
    user,
    isAuthenticated,
    isLoading,
    error,
    // actions
    login,
    register,
    updateAvatar,
    logout,
    fetchCurrentUser,
    checkAuth
  }
})
