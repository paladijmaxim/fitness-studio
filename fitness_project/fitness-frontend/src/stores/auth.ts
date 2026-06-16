import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import type { User } from '../types';
import { authService } from '../services/auth';

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null);

  const initAuth = () => {
    const storedUser = authService.getCurrentUser();
    if (storedUser) {
      user.value = storedUser;
    }
  };

  const setAuth = (userData: User) => {
    user.value = userData;
  };

  const logout = () => {
    user.value = null;
    authService.logout();
  };

  const isAdmin = computed(() => user.value?.role === 'admin');
  const isTrainer = computed(() => user.value?.role === 'trainer');
  const isClient = computed(() => user.value?.role === 'client');

  return { user, initAuth, setAuth, logout, isAdmin, isTrainer, isClient };
});