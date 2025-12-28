import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Products API
export const productsApi = {
  list: (params?: any) => api.get('/products', { params }),
  get: (id: number) => api.get(`/products/${id}`),
  getSimilar: (id: number) => api.get(`/products/${id}/similar`),
  getForecast: (id: number, days: number = 30) =>
    api.get(`/products/${id}/price-forecast`, { params: { days } }),
};

// Search API
export const searchApi = {
  search: (query: string, params?: any) =>
    api.get('/search', { params: { q: query, ...params } }),
};

// Recommendations API
export const recommendationsApi = {
  getUserRecommendations: (userId: number, method: string = 'hybrid') =>
    api.get(`/recommendations/for-user/${userId}`, { params: { method } }),
  submitFeedback: (feedback: any) =>
    api.post('/recommendations/feedback', feedback),
};

// Chatbot API
export const chatbotApi = {
  sendMessage: (message: string, sessionId: string, context?: any) =>
    api.post('/chat/message', { message, session_id: sessionId, context }),
  getSuggestions: (query: string, industry?: string) =>
    api.post('/chat/suggestions', { query, industry }),
  clearSession: (sessionId: string) =>
    api.delete(`/chat/session/${sessionId}`),
};

// Comparisons API
export const comparisonsApi = {
  create: (data: any) => api.post('/comparisons', data),
  get: (id: number) => api.get(`/comparisons/${id}`),
  analyze: (id: number) => api.get(`/comparisons/${id}/analyze`),
};

// Industries API
export const industriesApi = {
  list: () => api.get('/industries'),
  getCategories: (industryId: number) =>
    api.get(`/industries/${industryId}/categories`),
};

// Analytics API
export const analyticsApi = {
  getOverview: () => api.get('/analytics/overview'),
};

export default api;
