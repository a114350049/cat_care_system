import client from './client';

export const notificationsAPI = {
  // 獲取通知列表
  getNotifications: (params = {}) => client.get('/notifications', { params }),

  // 標記單個通知已讀
  markAsRead: (notificationId) => 
    client.put(`/notifications/${notificationId}/read`, {}),

  // 批量標記已讀
  markMultipleAsRead: (notificationIds) => 
    client.put('/notifications/batch-read', { notification_ids: notificationIds }),

  // 刪除通知
  deleteNotification: (notificationId) => 
    client.delete(`/notifications/${notificationId}`),

  // 清空所有通知
  clearAll: () => client.delete('/notifications/clear-all'),
};
