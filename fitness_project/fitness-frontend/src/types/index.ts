export interface User {
    id: number;
    username: string;
    email: string;
    role: 'admin' | 'client' | 'trainer';
    phone?: string;
  }
  
  export interface Workout {
    id: number;
    training_type: number;
    training_type_name: string;
    trainer: number;
    trainer_name: string;
    datetime: string;
    duration_minutes: number;
    max_capacity: number;
    current_bookings: number;
    is_full: boolean;
    is_completed: boolean;
    price?: number;
  }
  
  export interface Booking {
    id: number;
    client: number;
    client_name: string;
    workout: number;
    workout_info: {
      type: string;
      trainer: string;
      datetime: string;
      duration: number;
      price?: string;
    };
    booking_date: string;
    status: 'active' | 'cancelled' | 'completed';
  }
  
  export interface WorkoutFilters {
    price_min?: number;
    price_max?: number;
    training_type?: number;
    trainer?: number;
    date_from?: string;
    date_to?: string;
  }
  
  export interface AuthResponse {
    user: User;
    token: string;
  }