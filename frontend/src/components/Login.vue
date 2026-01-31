<template>
  <div style="max-width: 350px; margin: 60px auto; padding: 24px; border: 1px solid #eee; border-radius: 8px;">
    <h2 style="text-align:center; margin-bottom: 18px;">Iniciar sesión</h2>
    <form @submit.prevent="handleLogin" style="display: flex; flex-direction: column; gap: 12px;">
      <input v-model="username" type="text" placeholder="Usuario" required autofocus />
      <input v-model="password" type="password" placeholder="Contraseña" required />
      <button type="submit" :disabled="loading">{{ loading ? 'Ingresando...' : 'Entrar' }}</button>
      <div v-if="error" style="color: red; font-size: 0.95em; text-align:center;">{{ error }}</div>
    </form>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api/axios'

const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)
const router = useRouter()

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    const res = await api.post('/api/login/', {
      username: username.value,
      password: password.value
    })
    // Guardar el token en localStorage
    if (res.data && res.data.token) {
      localStorage.setItem('token', res.data.token)
    }
    // Redirigir al dashboard si login exitoso
    router.push('/dashboard')
  } catch (err) {
    error.value = err.response?.data?.error || 'Error de autenticación'
  } finally {
    loading.value = false
  }
}
</script>
