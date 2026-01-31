import axios from "axios"


const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000",
  withCredentials: true,
})


// Función para leer cookies
function getCookie(name) {
  const value = `; ${document.cookie}`
  const parts = value.split(`; ${name}=`)
  if (parts.length === 2) return parts.pop().split(';').shift()
}

// Interceptor para agregar CSRF token si existe
api.interceptors.request.use(config => {
  // JWT opcional
  const token = localStorage.getItem("token")
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  // CSRF para Django
  const csrf = getCookie("csrftoken")
  if (csrf) {
    config.headers["X-CSRFToken"] = csrf
  }
  return config
})

export default api
