import api from './axios'

export const callsApi = {
    initiate: (leadId) => api.post('calls/initiate', null, { params: { lead_id: leadId } }),
    getLogs: () => api.get('calls'),
    getLog: (id) => api.get(`calls/${id}`),
}
