<template>
    <div>
      <h1 class="page-title">Расписание тренировок</h1>
      
      <div class="filters">
        <h3 style="margin-bottom: 16px;">Фильтры</h3>
        <div class="filters-grid">
          <div class="form-group">
            <label>Цена от</label>
            <input
              v-model.number="filters.price_min"
              type="number"
              class="form-control"
              placeholder="Минимальная цена"
            />
          </div>
          
          <div class="form-group">
            <label>Цена до</label>
            <input
              v-model.number="filters.price_max"
              type="number"
              class="form-control"
              placeholder="Максимальная цена"
            />
          </div>
  
          <div class="form-group">
            <label>Дата от</label>
            <input
              v-model="filters.date_from"
              type="datetime-local"
              class="form-control"
            />
          </div>
  
          <div class="form-group">
            <label>Дата до</label>
            <input
              v-model="filters.date_to"
              type="datetime-local"
              class="form-control"
            />
          </div>
        </div>
        
        <div style="display: flex; gap: 12px;">
          <button @click="applyFilters" class="btn btn-primary">Применить</button>
          <button @click="resetFilters" class="btn btn-secondary">Сбросить</button>
        </div>
      </div>
      
      <div v-if="loading" class="loading">
        <div class="spinner"></div>
        <p>Загрузка тренировок...</p>
      </div>
  
      <div v-else-if="workouts.length === 0" class="loading">
        <p>Нет доступных тренировок</p>
      </div>
  
      <div v-else class="grid">
        <div v-for="workout in workouts" :key="workout.id" class="card">
          <div class="workout-header">
            <div>
              <h3 class="workout-title">{{ workout.training_type_name }}</h3>
              <p class="workout-trainer">Тренер: {{ workout.trainer_name }}</p>
            </div>
            <div class="workout-price">{{ workout.price }} ₽</div>
          </div>
  
          <div class="workout-details">
            <div class="detail-item">
              {{ formatDateTime(workout.datetime) }}
            </div>
            <div class="detail-item">
              {{ workout.duration_minutes }} минут
            </div>
            <div class="detail-item">
              Мест: {{ workout.max_capacity - workout.current_bookings }} / {{ workout.max_capacity }}
            </div>
          </div>
  
          <button
            v-if="canBook && !workout.is_full && !workout.is_completed"
            @click="bookWorkout(workout.id)"
            :disabled="booking"
            class="btn btn-primary"
            style="width: 100%"
          >
            {{ booking ? 'Запись...' : 'Записаться' }}
          </button>
  
          <button
            v-else-if="workout.is_full"
            disabled
            class="btn btn-secondary"
            style="width: 100%; opacity: 0.6"
          >
            Мест нет
          </button>
  
          <button
            v-else-if="workout.is_completed"
            disabled
            class="btn btn-secondary"
            style="width: 100%"
          >
            Тренировка проведена
          </button>
        </div>
      </div>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, onMounted, computed } from 'vue';
  import { format } from 'date-fns';
  import { ru } from 'date-fns/locale';
  import { useAuthStore } from '../stores/auth';
  import { workoutsService } from '../services/workouts';
  import type { Workout, WorkoutFilters } from '../types';
  
  const authStore = useAuthStore();
  const workouts = ref<Workout[]>([]);
  const loading = ref(false);
  const booking = ref(false);
  const filters = ref<WorkoutFilters>({});
  
  const canBook = computed(() => authStore.isClient);
  
  const formatDateTime = (date: string) => {
    return format(new Date(date), 'dd MMMM yyyy, HH:mm', { locale: ru });
  };
  
  const fetchWorkouts = async () => {
    loading.value = true;
    try {
      workouts.value = await workoutsService.getWorkouts(filters.value);
    } finally {
      loading.value = false;
    }
  };
  
  const applyFilters = () => {
    fetchWorkouts();
  };
  
  const resetFilters = () => {
    filters.value = {};
    fetchWorkouts();
  };
  
  const bookWorkout = async (workoutId: number) => {
    booking.value = true;
    try {
      await workoutsService.bookWorkout(workoutId);
      alert('Вы успешно записаны на тренировку!');
      await fetchWorkouts();
    } catch (error) {
      console.error(error);
    } finally {
      booking.value = false;
    }
  };
  
  onMounted(() => {
    fetchWorkouts();
  });
  </script>
  
  <style scoped>
  .page-title {
    font-size: 32px;
    margin-bottom: 32px;
    color: #1e293b;
  }
  
  .workout-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 16px;
    padding-bottom: 16px;
    border-bottom: 1px solid #e2e8f0;
  }
  
  .workout-title {
    font-size: 18px;
    font-weight: bold;
    color: #1e293b;
    margin-bottom: 4px;
  }
  
  .workout-trainer {
    font-size: 14px;
    color: #64748b;
  }
  
  .workout-price {
    font-size: 20px;
    font-weight: bold;
    color: #3b82f6;
  }
  
  .workout-details {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-bottom: 20px;
  }
  
  .detail-item {
    font-size: 14px;
    color: #475569;
  }
  </style>