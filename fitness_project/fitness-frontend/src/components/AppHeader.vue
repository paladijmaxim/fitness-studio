<template>
    <header class="header">
      <div class="container">
        <div class="header-content">
          <router-link to="/" class="logo">Фитнес-студия</router-link>
          
          <nav class="nav">
            <router-link to="/workouts" class="nav-link">Тренировки</router-link>
            
            <router-link v-if="authStore.isClient" to="/my-bookings" class="nav-link">
              Мои записи
            </router-link>
            
            <router-link v-if="authStore.isTrainer" to="/trainer" class="nav-link">
              Панель тренера
            </router-link>
            
            <router-link v-if="authStore.isAdmin" to="/admin" class="nav-link">
            Админ панель
          </router-link>
            
            <button @click="handleLogout" class="btn btn-secondary">Выйти</button>
          </nav>
        </div>
      </div>
    </header>
  </template>
  
  <script setup lang="ts">
  import { useAuthStore } from '../stores/auth';
  
  const authStore = useAuthStore();
  
  const handleLogout = () => {
    authStore.logout();
  };
  </script>