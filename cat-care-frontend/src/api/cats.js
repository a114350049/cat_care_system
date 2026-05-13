import client from './client';

export const catsAPI = {
  // 獲取所有貓咪
  getCats: () => client.get('/cats'),

  // 創建貓咪
  createCat: (data) => client.post('/cats', data),

  // 獲取貓咪詳情
  getCatDetail: (catId) => client.get(`/cats/${catId}`),

  // 更新貓咪信息
  updateCat: (catId, data) => client.put(`/cats/${catId}`, data),

  // 刪除貓咪
  deleteCat: (catId) => client.delete(`/cats/${catId}`),
};
