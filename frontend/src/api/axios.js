import axios from 'axios'

// Base Axios instance pointing to FastAPI backend
const api = axios.create({
    baseURL: 'http://localhost:8000/api',
    headers: { 'Content-Type': 'application/json' },
})

// Request interceptor: attach Bearer JWT token from localStorage
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('access_token')
    if (token) config.headers.Authorization = `Bearer ${token}`
    return config
})

// Response interceptor: redirect to login on 401
api.interceptors.response.use(
    (res) => res,
    (err) => {
        const message = err.response?.data?.detail || err.message || 'An error occurred'
        console.error('[API Error]', {
            status: err.response?.status,
            path: err.config?.url,
            message
        })

        if (err.response?.status === 401) {
            localStorage.removeItem('access_token')
            localStorage.removeItem('user')
            window.location.href = '/login'
        }
        return Promise.reject(err)
    }
)

export default api
