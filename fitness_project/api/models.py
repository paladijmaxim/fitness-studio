from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta
from typing import Optional, Any, Union


class User(AbstractUser):
    """
    Модель пользователя с расширенными полями.
    
    Attributes:
        role: Роль пользователя (admin/client/trainer)
        phone: Номер телефона пользователя
    """
    
    ROLE_CHOICES = (
        ('admin', 'Администратор'),
        ('client', 'Клиент'),
        ('trainer', 'Тренер'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='client')
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self) -> str:
        """
        Возвращает строковое представление пользователя.
        
        Returns:
            str: Имя пользователя с его ролью
        """
        return f"{self.username} ({self.get_role_display()})"
    
    def save(self, *args: Any, **kwargs: Any) -> None:
        """
        Переопределенный метод сохранения.
        Если пользователь является суперпользователем, автоматически устанавливает роль 'admin'.
        
        Args:
            *args: Позиционные аргументы
            **kwargs: Именованные аргументы
        """
        if self.is_superuser:
            self.role = 'admin'
        super().save(*args, **kwargs)


class TrainingType(models.Model):
    """
    Модель типа тренировки.
    
    Attributes:
        name: Название тренировки
        description: Описание тренировки
        price: Стоимость одной тренировки
    """
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self) -> str:
        """Возвращает название типа тренировки."""
        return self.name


class TrainerProfile(models.Model):
    """
    Модель профиля тренера.
    
    Attributes:
        user: Связанный пользователь (OneToOne)
        bio: Биография тренера
        experience_years: Опыт работы в годах
    """
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, limit_choices_to={'role': 'trainer'})
    bio = models.TextField(blank=True)
    experience_years = models.PositiveIntegerField(default=0)

    def __str__(self) -> str:
        """Возвращает строковое представление профиля тренера."""
        return f"Тренер: {self.user.username}"



class Workout(models.Model):
    training_type = models.ForeignKey(TrainingType, on_delete=models.CASCADE, related_name='workouts')
    trainer = models.ForeignKey(TrainerProfile, on_delete=models.CASCADE, related_name='workouts')
    datetime = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=60)
    max_capacity = models.PositiveIntegerField(default=10)
    is_completed = models.BooleanField(default=False)

    class Meta:
        ordering = ['datetime']

    def __str__(self) -> str:
        """Возвращает строковое представление тренировки."""
        return f"{self.training_type.name} - {self.datetime.strftime('%d.%m.%Y %H:%M')}"

    @property
    def current_bookings(self) -> int:
        """
        Возвращает количество активных записей на тренировку.
        
        Returns:
            int: Количество записей со статусом 'active'
        """
        return self.bookings.filter(status='active').count()

    @property
    def is_full(self) -> bool:
        """
        Проверяет, заполнена ли тренировка.
        
        Returns:
            bool: True если количество записей достигло максимума
        """
        return self.current_bookings >= self.max_capacity
        

class Booking(models.Model):
    """
    Модель записи клиента на тренировку.
    
    Attributes:
        client: Клиент (связь ForeignKey)
        workout: Тренировка (связь ForeignKey)
        booking_date: Дата создания записи
        status: Статус записи (active/cancelled/completed)
    """
    
    STATUS_CHOICES = (
        ('active', 'Активна'),
        ('cancelled', 'Отменена'),
        ('completed', 'Проведена'),
    )
    client = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'client'}, related_name='bookings')
    workout = models.ForeignKey(Workout, on_delete=models.CASCADE, related_name='bookings')
    booking_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')

    class Meta:
        unique_together = ['client', 'workout']

    def __str__(self) -> str:
        """Возвращает строковое представление записи."""
        return f"{self.client.username} -> {self.workout}"

    def clean(self) -> None:
        """
        Валидация записи перед сохранением.
        
        Raises:
            ValidationError: Если тренировка уже началась или заполнена
        """
        if self.workout.datetime < timezone.now():
            raise ValidationError("Нельзя записаться на тренировку, которая уже началась")
        # Проверка заполненности через количество записей
        active_bookings = Booking.objects.filter(workout=self.workout, status='active').count()
        if active_bookings >= self.workout.max_capacity and self.status == 'active':
            raise ValidationError(f"Тренировка заполнена (макс {self.workout.max_capacity} человек)")

    def cancel(self) -> None:
        """
        Отмена записи на тренировку.
        
        Raises:
            ValidationError: Если до начала тренировки осталось менее 2 часов
        """
        now = timezone.now()
        if self.workout.datetime - now < timedelta(hours=2):
            raise ValidationError("Отменить запись можно не позднее чем за 2 часа до начала")
        self.status = 'cancelled'
        self.save()