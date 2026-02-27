import api from './axios'

export const campaignsApi = {
    list: () => api.get('campaigns'),
    create: (data) => api.post('campaigns', data),
    launch: (id) => api.post(`campaigns/${id}/launch`),
    stats: (id) => api.get(`campaigns/${id}/stats`),
}
