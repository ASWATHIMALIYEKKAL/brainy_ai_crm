import api from './axios'

export const authApi = {
    register: (data) => api.post('auth/register', data),
    login: (data) => api.post('auth/login', data),
    me: () => api.get('auth/me'),
    refresh: (token) => api.post('auth/refresh', { refresh_token: token }),
}
