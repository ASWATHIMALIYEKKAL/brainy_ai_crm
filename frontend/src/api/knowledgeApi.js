import api from './axios'

export const knowledgeApi = {
    listDocs: () => api.get('kb/docs'),
    createDoc: (data) => api.post('kb/docs', data),
    uploadPdf: (formData) => api.post('kb/upload', formData, { headers: { 'Content-Type': 'multipart/form-data' } }),
    search: (data) => api.post('kb/search', data),
    deleteDoc: (id) => api.delete(`kb/docs/${id}`),
}
