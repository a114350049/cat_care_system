import client from './client';

export const usersAPI = {
  // 獲取用戶資料
  getProfile: () => client.get('/users/profile'),

  // 更新用戶資料
  updateProfile: (data) => client.put('/users/profile', data),
};
