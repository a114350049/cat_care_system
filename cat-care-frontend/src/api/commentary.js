import client from './client';

export const commentaryAPI = {
  // 獲取評語歷史列表
  getCommentaryList: (catId, params = {}) =>
    client.get(`/daily-commentaries/${catId}`, { params }),

  // 獲取今日評語
  getTodayCommentary: (catId) =>
    client.get(`/daily-commentaries/${catId}/today`),

  // 手動生成評語
  generateCommentary: (catId) =>
    client.post(`/daily-commentaries/${catId}/generate`, {}),

  // 重新發送評語通知
  resendCommentary: (commentaryId, channels = ['in_app']) =>
    client.post(`/daily-commentaries/${commentaryId}/send`, { channels }),
};
