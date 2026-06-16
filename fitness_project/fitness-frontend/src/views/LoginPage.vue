<template>
    <div class="login-container">
      <div class="login-card">
        <h1 class="login-title">Вход в систему</h1>
        
        <form @submit.prevent="handleLogin">
          <div class="form-group">
            <label>Имя пользователя</label>
            <input
              v-model="username"
              type="text"
              class="form-control"
              required
            />
          </div>
          
          <div class="form-group">
            <label>Пароль</label>
            <input
              v-model="password"
              type="password"
              class="form-control"
              required
            />
          </div>
          
          <button type="submit" class="btn btn-primary" style="width: 100%">
            Войти
          </button>
        </form>
        
        <p class="register-link">
          Нет аккаунта? <router-link to="/register">Зарегистрироваться</router-link>
        </p>
      </div>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref } from 'vue';
  import { useRouter } from 'vue-router';
  import { authService } from '../services/auth';
  import { useAuthStore } from '../stores/auth';
  
  const router = useRouter();
  const authStore = useAuthStore();
  const username = ref('');
  const password = ref('');
  
  const handleLogin = async () => {
    try {
      const response = await authService.login(username.value, password.value);
      authStore.setAuth(response.user);
      alert('Добро пожаловать!');
      router.push('/');
    } catch (error) {
      alert('Ошибка входа');
    }
  };
  </script>
  
  <style scoped>
  .login-container {
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 80vh;
  }
  
  .login-card {
    background: white;
    border-radius: 16px;
    padding: 40px;
    width: 100%;
    max-width: 400px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  }
  
  .login-title {
    font-size: 28px;
    margin-bottom: 32px;
    text-align: center;
    color: #1e293b;
  }
  
  .register-link {
    text-align: center;
    margin-top: 20px;
    color: #64748b;
  }
  
  .register-link a {
    color: #3b82f6;
    text-decoration: none;
  }
  </style>