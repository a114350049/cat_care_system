import client from './client';

export const healthAPI = {
  // 獲取健康指標
  getHealthMetrics: (catId, date) =>
    client.get(`/health/metrics/${catId}`, { params: date ? { date } : {} }),

  // 獲取健康評估
  getHealthAssessment: (catId, date) =>
    client.get(`/health/assessment/${catId}`, { params: date ? { date } : {} }),

  // 獲取健康趨勢
  getHealthTrend: (catId, days = 7) =>
    client.get(`/health/trend/${catId}`, { params: { days } }),
};
