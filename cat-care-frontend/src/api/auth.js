import client from './client';

export const authAPI = {
  // 用戶註冊
  register: (data) => client.post('/auth/register', data),

  // 用戶登錄
  login: (data) => client.post('/auth/login', data),

  // 刷新 Token
  refreshToken: () => client.post('/auth/refresh', {}),
};
