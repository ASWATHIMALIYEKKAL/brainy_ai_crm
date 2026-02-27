import api from './axios'

export const leadsApi = {
    list: (params) => api.get('leads', { params }),
    create: (data) => api.post('leads', data),
    get: (id) => api.get(`leads/${id}`),
    update: (id, data) => api.put(`leads/${id}`, data),
    delete: (id) => api.delete(`leads/${id}`),
    qualify: (id) => api.post(`leads/${id}/qualify`),
    timeline: (id) => api.get(`leads/${id}/timeline`),
    startChat: (id) => api.post(`conversations/start`, { lead_id: id }),
}
