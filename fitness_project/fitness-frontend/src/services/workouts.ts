import api from './api';
import type { Workout, Booking, WorkoutFilters } from '../types';

export const workoutsService = {
  async getWorkouts(filters?: WorkoutFilters): Promise<Workout[]> {
    const response = await api.get('/workouts/', { params: filters });
    return response.data;
  },

  async bookWorkout(workoutId: number): Promise<Booking> {
    const response = await api.post('/bookings/', { workout: workoutId });
    return response.data;
  },

  async getMyBookings(): Promise<Booking[]> {
    const response = await api.get('/bookings/');
    return response.data;
  },

  async cancelBooking(bookingId: number): Promise<void> {
    await api.post(`/bookings/${bookingId}/cancel/`);
  },

  async completeWorkout(bookingId: number): Promise<void> {
    await api.post(`/bookings/${bookingId}/complete/`);
  },
};