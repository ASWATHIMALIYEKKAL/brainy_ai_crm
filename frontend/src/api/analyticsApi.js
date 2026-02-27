import api from './axios'

export const analyticsApi = {
    dashboard: () => api.get('analytics/dashboard'),
    pipeline: () => api.get('analytics/pipeline'),
    reports: () => api.get('analytics/reports'),
    insights: () => api.get('analytics/insights'),
}
