<template>
    <div>
      <h1 class="page-title">Мои записи</h1>
      
      <div v-if="loading" class="loading">
        <div class="spinner"></div>
      </div>
  
      <div v-else-if="bookings.length === 0" class="loading">
        <p>У вас пока нет записей</p>
        <router-link to="/workouts" class="btn btn-primary" style="margin-top: 16px;">
          Записаться на тренировку
        </router-link>
      </div>
  
      <div v-else class="grid">
        <div v-for="booking in bookings" :key="booking.id" class="card">
          <div class="booking-header">
            <h3 class="booking-title">{{ booking.workout_info.type }}</h3>
            <span :class="['badge', getStatusClass(booking.status)]">
              {{ getStatusText(booking.status) }}
            </span>
          </div>
          
          <div class="booking-details">
            <div class="detail-item">Тренер: {{ booking.workout_info.trainer }}</div>
            <div class="detail-item">{{ formatDateTime(booking.workout_info.datetime) }}</div>
            <div class="detail-item">⏱{{ booking.workout_info.duration }} минут</div>
            <div class="detail-item">{{ booking.workout_info.price }} ₽</div>
            <div class="detail-item">Запись от: {{ formatDate(booking.booking_date) }}</div>
          </div>
          
          <button
            v-if="booking.status === 'active' && canCancel(booking.workout_info.datetime)"
            @click="cancelBooking(booking.id)"
            :disabled="cancelling"
            class="btn btn-danger"
            style="width: 100%"
          >
            {{ cancelling ? 'Отмена...' : 'Отменить запись' }}
          </button>
          
          <div v-else-if="booking.status === 'active'" class="warning">
            Отменить можно не позднее чем за 2 часа до начала
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, onMounted } from 'vue';
  import { format, differenceInHours, parseISO } from 'date-fns';
  import { ru } from 'date-fns/locale';
  import { workoutsService } from '../services/workouts';
  import type { Booking } from '../types';
  
  const bookings = ref<Booking[]>([]);
  const loading = ref(false);
  const cancelling = ref(false);
  
  const formatDateTime = (date: string) => {
    return format(new Date(date), 'dd MMMM yyyy, HH:mm', { locale: ru });
  };
  
  const formatDate = (date: string) => {
    return format(new Date(date), 'dd.MM.yyyy HH:mm');
  };
  
  const getStatusClass = (status: string) => {
    switch (status) {
      case 'active': return 'badge-active';
      case 'cancelled': return 'badge-cancelled';
      case 'completed': return 'badge-completed';
      default: return '';
    }
  };
  
  const getStatusText = (status: string) => {
    switch (status) {
      case 'active': return 'Активна';
      case 'cancelled': return 'Отменена';
      case 'completed': return 'Проведена';
      default: return status;
    }
  };
  
  const canCancel = (datetime: string) => {
    const hoursDiff = differenceInHours(new Date(datetime), new Date());
    return hoursDiff >= 2;
  };
  
  const fetchBookings = async () => {
    loading.value = true;
    try {
      bookings.value = await workoutsService.getMyBookings();
    } finally {
      loading.value = false;
    }
  };
  
  const cancelBooking = async (bookingId: number) => {
    cancelling.value = true;
    try {
      await workoutsService.cancelBooking(bookingId);
      alert('Запись отменена');
      await fetchBookings();
    } catch (error: any) {
      alert(error.response?.data?.error || 'Ошибка отмены');
    } finally {
      cancelling.value = false;
    }
  };
  
  onMounted(() => {
    fetchBookings();
  });
  </script>
  
  <style scoped>
  .page-title {
    font-size: 32px;
    margin-bottom: 32px;
    color: #1e293b;
  }
  
  .booking-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
    padding-bottom: 16px;
    border-bottom: 1px solid #e2e8f0;
  }
  
  .booking-title {
    font-size: 20px;
    font-weight: bold;
    color: #1e293b;
  }
  
  .booking-details {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-bottom: 20px;
  }
  
  .detail-item {
    font-size: 14px;
    color: #475569;
  }
  
  .warning {
    background: #fef3c7;
    color: #92400e;
    padding: 8px;
    border-radius: 8px;
    font-size: 12px;
    text-align: center;
  }
  </style>