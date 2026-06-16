<template>
    <div class="register-container">
      <div class="register-card">
        <h1 class="register-title">Регистрация</h1>
        
        <form @submit.prevent="handleRegister">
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
            <label>Email</label>
            <input
              v-model="email"
              type="email"
              class="form-control"
              required
            />
          </div>
          
          <div class="form-group">
            <label>Телефон</label>
            <input
              v-model="phone"
              type="tel"
              class="form-control"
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
            Зарегистрироваться
          </button>
        </form>
        
        <p class="login-link">
          Уже есть аккаунт? <router-link to="/login">Войти</router-link>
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
  const email = ref('');
  const phone = ref('');
  const password = ref('');
  
  const handleRegister = async () => {
    try {
      const response = await authService.register({
        username: username.value,
        email: email.value,
        password: password.value,
        phone: phone.value,
      });
      authStore.setAuth(response.user);
      alert('Регистрация успешна!');
      router.push('/');
    } catch (error) {
      alert('Ошибка регистрации');
    }
  };
  </script>
  
  <style scoped>
  .register-container {
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 80vh;
  }
  
  .register-card {
    background: white;
    border-radius: 16px;
    padding: 40px;
    width: 100%;
    max-width: 400px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  }
  
  .register-title {
    font-size: 28px;
    margin-bottom: 32px;
    text-align: center;
    color: #1e293b;
  }
  
  .login-link {
    text-align: center;
    margin-top: 20px;
    color: #64748b;
  }
  
  .login-link a {
    color: #3b82f6;
    text-decoration: none;
  }
  </style>