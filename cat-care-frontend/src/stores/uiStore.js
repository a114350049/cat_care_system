import { create } from 'zustand';

export const useUIStore = create((set) => ({
  // 狀態
  sidebarCollapsed: false,
  notificationCount: 0,
  theme: 'light',

  // 動作
  toggleSidebar: () =>
    set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),

  setSidebarCollapsed: (collapsed) => set({ sidebarCollapsed: collapsed }),

  setNotificationCount: (count) => set({ notificationCount: count }),

  setTheme: (theme) => {
    localStorage.setItem('theme', theme);
    set({ theme });
  },

  loadTheme: () => {
    const theme = localStorage.getItem('theme') || 'light';
    set({ theme });
  },
}));
