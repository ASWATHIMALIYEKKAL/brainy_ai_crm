import api from './axios'

export const tenantsApi = {
    getSettings: () => api.get('tenants/settings'),
    updateSettings: (data) => api.put('tenants/settings', data),
}
