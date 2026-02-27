import api from './axios'

export const conversationsApi = {
    list: () => api.get('/conversations'),

    start: (data) =>
        api.post('/conversations/start', data),

    getByLeadId: (leadId) =>
        api.get(`/conversations/lead/${leadId}`),

    getMessages: (id) =>
        api.get(`/conversations/${id}/messages`),

    sendMessage: (id, data) =>
        api.post(`/conversations/${id}/messages`, data),

    triggerAI: (id, content) =>
        api.post(`/conversations/${id}/messages`, {
            content: content || "Please reply.",
            sender: "agent",
            message_type: "text",
            metadata: { trigger_ai: true }
        }),

    sendDirect: (data) =>
        api.post('/conversations/messages/send', data),
}