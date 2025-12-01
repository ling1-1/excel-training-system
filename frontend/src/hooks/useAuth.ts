import { useState, useEffect } from 'react';
import { User } from '@/types';
import { getUser, saveUser, clearUser } from '@/utils/auth';

export const useAuth = () => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const currentUser = getUser();
    setUser(currentUser);
    setLoading(false);
  }, []);

  const login = (userData: User, token: string) => {
    saveUser(userData, token);
    setUser(userData);
  };

  const logout = () => {
    clearUser();
    setUser(null);
    window.location.href = '/login';
  };

  return {
    user,
    loading,
    isAuthenticated: !!user,
    login,
    logout,
  };
};