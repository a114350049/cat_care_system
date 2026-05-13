import client from './client';

export const feedingAPI = {
  // 記錄進食
  recordFeeding: (data) => client.post('/feeding-records', data),

  // 獲取進食記錄 (cat_id 作為查詢參數)
  getFeedingRecords: (params = {}) =>
    client.get('/feeding-records', { params }),

  // 刪除進食記錄
  deleteFeeding: (recordId) => client.delete(`/feeding-records/${recordId}`),
};
