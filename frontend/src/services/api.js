import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('stocksense_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const errorDetails = {
      message: error.response?.data?.detail || error.message || 'API request failed',
      status: error.response?.status,
      url: error.config?.url,
    };
    return Promise.reject(errorDetails);
  }
);

export const stockSenseApi = {
  async checkHealth() {
    const res = await apiClient.get('/health');
    return res.data;
  },

  async getMarketOverview() {
    const res = await apiClient.get('/market/overview');
    return res.data;
  },

  async getStocks(limit = 50) {
    const res = await apiClient.get(`/stocks?limit=${limit}`);
    return res.data;
  },

  async searchStocks(query) {
    const res = await apiClient.get(`/stocks/search?q=${encodeURIComponent(query)}`);
    return res.data;
  },

  async getStockDetail(symbol) {
    const res = await apiClient.get(`/stocks/${encodeURIComponent(symbol)}`);
    return res.data;
  },

  async getStockHistory(symbol, period = '1mo', interval = '1d') {
    const res = await apiClient.get(
      `/stocks/${encodeURIComponent(symbol)}/history?period=${period}&interval=${interval}`
    );
    return res.data;
  },

  async getNews(symbol = null, limit = 50, skip = 0) {
    let url = `/news?limit=${limit}&skip=${skip}`;
    if (symbol) {
      url += `&symbol=${encodeURIComponent(symbol)}`;
    }
    const res = await apiClient.get(url);
    return res.data;
  },

  async getNewsForCompany(symbol, limit = 50) {
    const res = await apiClient.get(`/news/company/${encodeURIComponent(symbol)}?limit=${limit}`);
    return res.data;
  },

  async getNewsDetail(articleId) {
    const res = await apiClient.get(`/news/${articleId}`);
    return res.data;
  },

  async ingestNews(symbols = null) {
    const url = symbols && symbols.length > 0
      ? `/news/ingest?${symbols.map((s) => `symbols=${encodeURIComponent(s)}`).join('&')}`
      : '/news/ingest';
    const res = await apiClient.post(url);
    return res.data;
  },

  // Watchlist Endpoints
  async getWatchlist() {
    const res = await apiClient.get('/watchlist');
    return res.data;
  },

  async addToWatchlist(symbol, notes = null) {
    const res = await apiClient.post('/watchlist', { symbol, notes });
    return res.data;
  },

  async removeFromWatchlist(symbol) {
    const res = await apiClient.delete(`/watchlist/${encodeURIComponent(symbol)}`);
    return res.data;
  },

  // AI & FinBERT Engine Endpoints
  async analyzeText(text) {
    const res = await apiClient.post('/ai/analyze-text', { text });
    return res.data;
  },

  async getEventCategories() {
    const res = await apiClient.get('/ai/events');
    return res.data;
  },

  async getSentimentSummary() {
    const res = await apiClient.get('/ai/sentiment-summary');
    return res.data;
  },

  async processArticleNLP(articleId) {
    const res = await apiClient.post(`/ai/process-article/${articleId}`);
    return res.data;
  },

  async processAllUnprocessed(limit = 50) {
    const res = await apiClient.post(`/ai/process-all-unprocessed?limit=${limit}`);
    return res.data;
  },

  // RAG & FAISS Vector Store Endpoints
  async searchRAG(query, symbol = null, topK = 5, minSimilarity = 0.15) {
    const res = await apiClient.post('/rag/search', {
      query,
      symbol,
      top_k: topK,
      min_similarity: minSimilarity,
    });
    return res.data;
  },

  async getRAGStats() {
    const res = await apiClient.get('/rag/stats');
    return res.data;
  },

  async indexArticleForRAG(articleId) {
    const res = await apiClient.post(`/rag/index-article/${articleId}`);
    return res.data;
  },

  async indexAllRAG() {
    const res = await apiClient.post('/rag/index-all');
    return res.data;
  },

  // Conversational RAG Chatbot Endpoints
  async askAssistant(question, sessionId = null, symbol = null, model = 'stocksense-4o') {
    const res = await apiClient.post('/chat/ask', {
      question,
      session_id: sessionId,
      symbol: symbol,
      model: model,
    });
    return res.data;
  },

  async getChatSessions() {
    const res = await apiClient.get('/chat/sessions');
    return res.data;
  },

  async getChatSession(sessionId) {
    const res = await apiClient.get(`/chat/sessions/${sessionId}`);
    return res.data;
  },

  async createChatSession(title = 'Market Intelligence Session') {
    const res = await apiClient.post('/chat/sessions', { title });
    return res.data;
  },

  // Export Endpoints
  async exportChatSession(sessionId, format = 'markdown') {
    const res = await apiClient.get(`/chat/sessions/${sessionId}/export?format=${format}`, {
      responseType: format === 'json' ? 'json' : 'text'
    });
    return res.data;
  },

  async exportQuickReport(question, answer, symbol = null, marketContext = null, citations = null, format = 'markdown') {
    const res = await apiClient.post('/chat/export-quick', {
      question,
      answer,
      symbol,
      market_context: marketContext,
      citations,
      format
    }, {
      responseType: format === 'json' ? 'json' : 'text'
    });
    return res.data;
  },

  // Background Scheduler & Worker Endpoints
  async getSchedulerStatus() {
    const res = await apiClient.get('/scheduler/status');
    return res.data;
  },

  async startScheduler() {
    const res = await apiClient.post('/scheduler/start');
    return res.data;
  },

  async pauseScheduler() {
    const res = await apiClient.post('/scheduler/pause');
    return res.data;
  },

  async triggerSchedulerTask(taskId) {
    const res = await apiClient.post(`/scheduler/trigger/${taskId}`);
    return res.data;
  },

  // System Diagnostics
  async getSystemStatus() {
    const res = await apiClient.get('/system/status');
    return res.data;
  },

  // Admin Dashboard Endpoints
  async getAdminUsers(search = '', status = 'all') {
    const params = new URLSearchParams();
    if (search && search.trim()) params.set('search', search.trim());
    if (status && status !== 'all') params.set('status', status);
    const qs = params.toString();
    const res = await apiClient.get(qs ? `/admin/users?${qs}` : '/admin/users');
    return res.data;
  },

  async updateAdminUser(userId, payload) {
    const res = await apiClient.patch(`/admin/users/${userId}`, payload);
    return res.data;
  },
};

export default stockSenseApi;
