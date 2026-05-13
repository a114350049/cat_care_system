import { useAuthStore } from '../stores/authStore';

export const useAuth = () => {
  const {
    token,
    user,
    isAuthenticated,
    loading,
    error,
    login,
    logout,
    setLoading,
    setError,
    clearError,
  } = useAuthStore();

  return {
    token,
    user,
    isAuthenticated,
    loading,
    error,
    login,
    logout,
    setLoading,
    setError,
    clearError,
  };
};
