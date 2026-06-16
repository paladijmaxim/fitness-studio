from typing import Any, Optional, Union, List
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework.permissions import BasePermission
from django.db.models import Count, Q, Sum, QuerySet
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter

from .models import User, TrainingType, TrainerProfile, Workout, Booking
from .serializers import UserSerializer, WorkoutSerializer, BookingSerializer, BookingCreateSerializer
from .filters import WorkoutFilter
from django.views.decorators.csrf import csrf_exempt 
from django.utils.decorators import method_decorator
import sentry_sdk


class IsAdmin(BasePermission):
    """
    Права доступа для администратора.
    Только пользователи с ролью 'admin' имеют доступ.
    """
    
    def has_permission(self, request: Request, view: Any) -> bool:
        """
        Проверяет, имеет ли пользователь права администратора.
        
        Args:
            request: HTTP запрос
            view: Представление
            
        Returns:
            bool: True если пользователь администратор
        """
        return request.user.is_authenticated and request.user.role == 'admin'


class IsTrainer(BasePermission):
    """
    Права доступа для тренера.
    Только пользователи с ролью 'trainer' имеют доступ.
    """
    
    def has_permission(self, request: Request, view: Any) -> bool:
        """
        Проверяет, имеет ли пользователь права тренера.
        
        Args:
            request: HTTP запрос
            view: Представление
            
        Returns:
            bool: True если пользователь тренер
        """
        return request.user.is_authenticated and request.user.role == 'trainer'


class IsClient(BasePermission):
    """
    Права доступа для клиента.
    Только пользователи с ролью 'client' имеют доступ.
    """
    
    def has_permission(self, request: Request, view: Any) -> bool:
        """
        Проверяет, имеет ли пользователь права клиента.
        
        Args:
            request: HTTP запрос
            view: Представление
            
        Returns:
            bool: True если пользователь клиент
        """
        return request.user.is_authenticated and request.user.role == 'client'


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet для управления пользователями.
    Доступен только для администраторов.
    
    Attributes:
        queryset: Все пользователи
        serializer_class: Сериализатор пользователей
        permission_classes: Права доступа (только админ)
    """
    
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]


class WorkoutViewSet(viewsets.ModelViewSet):
    """
    ViewSet для управления тренировками.
    GET - для всех авторизованных пользователей.
    POST/PUT/DELETE - только для администраторов.
    
    Attributes:
        serializer_class: Сериализатор тренировок
        filter_backends: Бэкенды фильтрации
        filterset_class: Класс фильтрации
        ordering_fields: Поля для сортировки
    """
    
    serializer_class = WorkoutSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = WorkoutFilter
    ordering_fields = ['datetime', 'training_type__price']

    def get_queryset(self) -> QuerySet[Workout]:
        """
        Возвращает queryset тренировок с аннотацией количества записей.
        
        Returns:
            QuerySet[Workout]: Список тренировок с дополнительным полем current_bookings
        """
        return Workout.objects.select_related('training_type', 'trainer__user')

    def get_permissions(self) -> List[BasePermission]:
        """
        Возвращает список прав доступа для разных действий.
        
        Returns:
            List[BasePermission]: Список permission классов
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            self.permission_classes = [IsAdmin]
        return super().get_permissions()
        # def list(self, request, *args, **kwargs):

        # 1 / 0  # ZeroDivisionError
        # return super().list(request, *args, **kwargs)


class BookingViewSet(viewsets.ModelViewSet):
    """
    ViewSet для управления записями на тренировки.
    Доступен только для авторизованных пользователей.
    
    Attributes:
        filter_backends: Бэкенды фильтрации
        permission_classes: Права доступа (только авторизованные)
    """
    
    filter_backends = [DjangoFilterBackend]
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        if request.user.role != 'client':
            return Response({'error': 'Только клиенты могут записываться'}, status=403)

        try:
            serializer = self.get_serializer(data=request.data, context={'request': request})
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            sentry_sdk.capture_exception(e)
            raise

    def get_serializer_class(self):
        """
        Возвращает нужный сериализатор в зависимости от действия.
        
        Returns:
            Сериализатор для создания или для чтения
        """
        if self.action == 'create':
            return BookingCreateSerializer
        return BookingSerializer

    def get_queryset(self) -> QuerySet[Booking]:
        """
        Возвращает queryset записей в зависимости от роли пользователя.
        
        Returns:
            QuerySet[Booking]: Отфильтрованный список записей
        """
        user: User = self.request.user
        queryset = Booking.objects.select_related(
            'client', 'workout__training_type', 'workout__trainer__user'
        )

        if user.role == 'admin':
            return queryset.all()
        elif user.role == 'trainer':
            return queryset.filter(workout__trainer__user=user)
        else:
            return queryset.filter(client=user)

    @action(detail=True, methods=['post'])
    def cancel(self, request: Request, pk: Optional[int] = None) -> Response:
        """
        Отмена записи на тренировку.
        
        Args:
            request: HTTP запрос
            pk: ID записи
            
        Returns:
            Response: JSON с результатом операции
        """
        booking: Booking = self.get_object()
        if request.user.role != 'client':
            return Response({'error': 'Только клиент может отменить запись'}, status=403)
        if booking.client != request.user:
            return Response({'error': 'Это не ваша запись'}, status=403)

        try:
            booking.cancel()
            return Response({'status': 'cancelled', 'message': 'Запись отменена'})
        except Exception as e:
            return Response({'error': str(e)}, status=400)

    @action(detail=True, methods=['post'])
    def complete(self, request: Request, pk: Optional[int] = None) -> Response:
        """
        Отметка тренировки как проведенной (доступно только тренеру).
        
        Args:
            request: HTTP запрос
            pk: ID записи
            
        Returns:
            Response: JSON с результатом операции
        """
        booking: Booking = self.get_object()
        if request.user.role != 'trainer':
            return Response({'error': 'Только тренер может отмечать тренировки'}, status=403)
        if booking.workout.trainer.user != request.user:
            return Response({'error': 'Это не ваша тренировка'}, status=403)

        booking.status = 'completed'
        booking.save()
        return Response({'status': 'completed', 'message': 'Тренировка отмечена как проведенная'})

    def create(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """
        Создание записи на тренировку (доступно только клиентам).
        
        Args:
            request: HTTP запрос
            *args: Позиционные аргументы
            **kwargs: Именованные аргументы
            
        Returns:
            Response: JSON с созданной записью
        """
        if request.user.role != 'client':
            return Response({'error': 'Только клиенты могут записываться'}, status=403)

        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@method_decorator(csrf_exempt, name='dispatch')
class AuthViewSet(viewsets.ViewSet):
    """
    ViewSet для аутентификации пользователей.
    Доступен всем пользователям (без авторизации).
    
    Attributes:
        permission_classes: Права доступа (разрешено всем)
    """
    
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'])
    def register(self, request: Request) -> Response:
        """
        Регистрация нового пользователя.
        
        Args:
            request: HTTP запрос с данными пользователя
            
        Returns:
            Response: JSON с токеном и данными пользователя
        """
        print("=== REGISTER CALLED ===")
        print("Request data:", request.data)
        
        username: Optional[str] = request.data.get('username')
        email: Optional[str] = request.data.get('email')
        password: Optional[str] = request.data.get('password')
        phone: str = request.data.get('phone', '')
        
        # Проверка на существующего пользователя
        if User.objects.filter(username=username).exists():
            return Response(
                {'error': 'Пользователь с таким именем уже существует'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Создание пользователя
        user: User = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role='client',
            phone=phone
        )
        
        # Создание токена
        from rest_framework.authtoken.models import Token
        token, created = Token.objects.get_or_create(user=user)
        
        # Возвращаем ответ
        return Response({
            'token': token.key,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role,
                'phone': user.phone
            }
        }, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'])
    def login(self, request: Request) -> Response:
        """
        Вход пользователя в систему.
        
        Args:
            request: HTTP запрос с логином и паролем
            
        Returns:
            Response: JSON с токеном и данными пользователя
        """
        print("=== LOGIN CALLED ===")
        from django.contrib.auth import authenticate
        
        username: Optional[str] = request.data.get('username')
        password: Optional[str] = request.data.get('password')
        user: Optional[User] = authenticate(username=username, password=password)
        
        if user:
            from rest_framework.authtoken.models import Token
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                'token': token.key,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'role': user.role,
                    'phone': user.phone
                }
            })
        return Response(
            {'error': 'Неверные учетные данные'}, 
            status=status.HTTP_400_BAD_REQUEST
        )


class StatsViewSet(viewsets.ViewSet):
    """
    ViewSet для получения статистики системы.
    Доступен только для администраторов.
    
    Attributes:
        permission_classes: Права доступа (только админ)
    """
    
    permission_classes = [IsAdmin]

    @action(detail=False, methods=['get'])
    def summary(self, request: Request) -> Response:
        """
        Возвращает сводную статистику по системе.
        
        Args:
            request: HTTP запрос
            
        Returns:
            Response: JSON со статистикой (клиенты, тренеры, записи, выручка)
        """
        total_clients: int = User.objects.filter(role='client').count()
        total_trainers: int = User.objects.filter(role='trainer').count()
        
        # аннотация количество записей по типам тренировок
        training_stats = TrainingType.objects.annotate(
            total_bookings=Count('workouts__bookings', filter=Q(workouts__bookings__status='active'))
        ).values('name', 'total_bookings')
        
        # агрегация общая выручка
        total_revenue: float = Booking.objects.filter(status='active').aggregate(
            total=Sum('workout__training_type__price')
        )['total'] or 0

        return Response({
            'total_clients': total_clients,
            'total_trainers': total_trainers,
            'training_stats': training_stats,
            'total_revenue': total_revenue,
        })