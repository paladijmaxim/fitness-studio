from django.core.management.base import BaseCommand
from api.models import User, TrainingType, TrainerProfile, Workout
from django.utils import timezone
from datetime import timedelta

class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными'

    def handle(self, *args, **options):
        # Создание типов тренировок
        types = [
            {'name': 'Йога', 'description': 'Расслабляющая йога', 'price': 1000},
            {'name': 'Пилатес', 'description': 'Укрепление мышц корпуса', 'price': 1200},
            {'name': 'Кроссфит', 'description': 'Интенсивная тренировка', 'price': 1500},
            {'name': 'Танцы', 'description': 'Зумба и танцевальные тренировки', 'price': 1100},
            {'name': 'Бокс', 'description': 'Бокс и единоборства', 'price': 1300},
        ]
        
        for t in types:
            TrainingType.objects.get_or_create(name=t['name'], defaults=t)
        
        # Создание тренеров
        trainer_users = [
            {'username': 'trainer1', 'password': 'trainer123', 'role': 'trainer'},
            {'username': 'trainer2', 'password': 'trainer123', 'role': 'trainer'},
            {'username': 'trainer3', 'password': 'trainer123', 'role': 'trainer'},
        ]
        
        for tu in trainer_users:
            user, created = User.objects.get_or_create(username=tu['username'], defaults=tu)
            if created:
                user.set_password(tu['password'])
                user.save()
                TrainerProfile.objects.get_or_create(user=user)
        
        # Создание тестового клиента
        User.objects.get_or_create(
            username='client1',
            defaults={'password': 'client123', 'role': 'client', 'email': 'client@example.com'}
        )
        
        # Создание тренировок на следующие дни
        trainers = TrainerProfile.objects.all()
        training_types = TrainingType.objects.all()
        
        for i in range(7):  # На 7 дней вперед
            for trainer in trainers:
                for tt in training_types[:2]:  # По 2 тренировки на тренера в день
                    workout_time = timezone.now() + timedelta(days=i, hours=10 + trainer.id * 2)
                    Workout.objects.get_or_create(
                        training_type=tt,
                        trainer=trainer,
                        datetime=workout_time,
                        defaults={
                            'duration_minutes': 60,
                            'max_capacity': 10,
                        }
                    )
        
        self.stdout.write(self.style.SUCCESS('Тестовые данные успешно добавлены!'))