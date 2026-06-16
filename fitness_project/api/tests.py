from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token
from .models import TrainingType, TrainerProfile, Workout, Booking

User = get_user_model()


class UserModelTest(TestCase):
    """Тесты для модели пользователя"""
    
    def test_create_user(self):
        """Тест 1: Создание обычного пользователя"""
        user = User.objects.create_user(
            username='testuser',
            email='test@test.com',
            password='testpass123'
        )
        self.assertEqual(user.username, 'testuser')
        self.assertEqual(user.role, 'client')
        self.assertTrue(user.check_password('testpass123'))

    def test_create_trainer(self):
        """Тест 2: Создание тренера"""
        user = User.objects.create_user(
            username='trainer',
            email='trainer@test.com',
            password='trainerpass',
            role='trainer'
        )
        self.assertEqual(user.role, 'trainer')

    def test_create_admin_direct(self):
        """Тест 3: Создание администратора (через прямое присвоение)"""
        user = User.objects.create_user(
            username='admin',
            email='admin@test.com',
            password='adminpass',
            role='admin'
        )
        user.is_staff = True
        user.is_superuser = True
        user.save()
        self.assertEqual(user.role, 'admin')
        self.assertTrue(user.is_staff)


class TrainingTypeTest(TestCase):
    """Тесты для типов тренировок"""
    
    def test_create_training_type(self):
        """Тест 4: Создание типа тренировки"""
        training = TrainingType.objects.create(
            name='Йога',
            description='Расслабляющая йога',
            price=1000
        )
        self.assertEqual(training.name, 'Йога')
        self.assertEqual(float(training.price), 1000.0)

    def test_training_type_str(self):
        """Тест 5: Строковое представление"""
        training = TrainingType.objects.create(name='Пилатес', price=1200)
        self.assertEqual(str(training), 'Пилатес')


class WorkoutModelTest(TestCase):
    """Тесты для модели тренировок"""
    
    def setUp(self):
        self.training_type = TrainingType.objects.create(name='Йога', price=1000)
        self.trainer_user = User.objects.create_user(
            username='trainer1',
            password='pass',
            role='trainer'
        )
        self.trainer = TrainerProfile.objects.create(
            user=self.trainer_user,
            experience_years=5
        )

    def test_create_workout(self):
        """Тест 6: Создание тренировки"""
        workout = Workout.objects.create(
            training_type=self.training_type,
            trainer=self.trainer,
            datetime=timezone.now() + timedelta(days=1),
            duration_minutes=60,
            max_capacity=10
        )
        self.assertEqual(workout.duration_minutes, 60)
        self.assertEqual(workout.max_capacity, 10)
        self.assertFalse(workout.is_completed)

    def test_workout_has_trainer(self):
        """Тест 7: Тренировка имеет тренера"""
        workout = Workout.objects.create(
            training_type=self.training_type,
            trainer=self.trainer,
            datetime=timezone.now() + timedelta(days=1),
            max_capacity=2
        )
        self.assertIsNotNone(workout.trainer)
        self.assertEqual(workout.trainer.user.username, 'trainer1')


class BookingModelTest(TestCase):
    """Тесты для модели записей"""
    
    def setUp(self):
        self.client_user = User.objects.create_user(
            username='client',
            password='pass',
            role='client'
        )
        self.training_type = TrainingType.objects.create(name='Йога', price=1000)
        self.trainer_user = User.objects.create_user(
            username='trainer',
            password='pass',
            role='trainer'
        )
        self.trainer = TrainerProfile.objects.create(user=self.trainer_user)
        self.workout = Workout.objects.create(
            training_type=self.training_type,
            trainer=self.trainer,
            datetime=timezone.now() + timedelta(days=1),
            max_capacity=5
        )

    def test_create_booking(self):
        """Тест 8: Создание записи на тренировку"""
        booking = Booking.objects.create(
            client=self.client_user,
            workout=self.workout,
            status='active'
        )
        self.assertEqual(booking.status, 'active')
        self.assertEqual(booking.client.username, 'client')

    def test_cancel_booking_before_2_hours(self):
        """Тест 9: Отмена записи за 3 часа до начала"""
        self.workout.datetime = timezone.now() + timedelta(hours=3)
        self.workout.save()
        
        booking = Booking.objects.create(
            client=self.client_user,
            workout=self.workout,
            status='active'
        )
        booking.cancel()
        self.assertEqual(booking.status, 'cancelled')

    def test_cannot_cancel_less_than_2_hours(self):
        """Тест 10: Нельзя отменить запись за 1 час до начала"""
        self.workout.datetime = timezone.now() + timedelta(hours=1)
        self.workout.save()
        
        booking = Booking.objects.create(
            client=self.client_user,
            workout=self.workout,
            status='active'
        )
        
        with self.assertRaises(Exception):
            booking.cancel()


class APITest(TestCase):
    """Тесты API"""
    
    def setUp(self):
        self.client_api = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@test.com',
            password='testpass'
        )
        self.token = Token.objects.create(user=self.user)
        self.training_type = TrainingType.objects.create(name='Йога', price=1000)
        self.trainer_user = User.objects.create_user(
            username='trainer',
            password='pass',
            role='trainer'
        )
        self.trainer = TrainerProfile.objects.create(user=self.trainer_user)
        self.workout = Workout.objects.create(
            training_type=self.training_type,
            trainer=self.trainer,
            datetime=timezone.now() + timedelta(days=1),
            max_capacity=5
        )

    def test_register_user_api(self):
        """Тест 11: API регистрации пользователя"""
        response = self.client_api.post('/api/auth/register/', {
            'username': 'newuser456',
            'email': 'new@test.com',
            'password': 'newpass123'
        })
        self.assertEqual(response.status_code, 201)
        self.assertIn('token', response.data)

    def test_login_api(self):
        """Тест 12: API входа в систему"""
        response = self.client_api.post('/api/auth/login/', {
            'username': 'testuser',
            'password': 'testpass'
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn('token', response.data)

    def test_get_workouts_api(self):
        """Тест 13: Получение списка тренировок"""
        self.client_api.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        response = self.client_api.get('/api/workouts/')
        self.assertEqual(response.status_code, 200)

    def test_book_workout_api(self):
        """Тест 14: Запись на тренировку через API"""
        self.client_api.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        response = self.client_api.post('/api/bookings/', {'workout': self.workout.id})
        self.assertEqual(response.status_code, 201)