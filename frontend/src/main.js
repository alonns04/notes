import { createApp } from 'vue'
import './style.css'
import App from './App.vue'
import router from './router'   // <--- importamos el router

createApp(App)
  .use(router)                 // <--- usamos el router
  .mount('#app')
