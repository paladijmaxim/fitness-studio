from django.contrib import admin
from .models import User, TrainingType, TrainerProfile, Workout, Booking

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role', 'phone')
    list_filter = ('role',)
    search_fields = ('username', 'email')

@admin.register(TrainingType)
class TrainingTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'price')
    search_fields = ('name',)

@admin.register(TrainerProfile)
class TrainerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'experience_years')
    search_fields = ('user__username',)

@admin.register(Workout)
class WorkoutAdmin(admin.ModelAdmin):
    list_display = ('training_type', 'trainer', 'datetime', 'max_capacity', 'is_completed')
    list_filter = ('is_completed', 'training_type')
    search_fields = ('trainer__user__username',)

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('client', 'workout', 'status', 'booking_date')
    list_filter = ('status',)
    search_fields = ('client__username',)