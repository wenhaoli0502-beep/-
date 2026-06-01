import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import { apiClient } from './api'

import './style.css'

apiClient._onUnauthorized = () => {
  if (router.currentRoute.value.path !== '/') {
    router.push('/')
  }
}

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.mount('#app')