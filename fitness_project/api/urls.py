from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, WorkoutViewSet, BookingViewSet, AuthViewSet, StatsViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'workouts', WorkoutViewSet, basename='workout')
router.register(r'bookings', BookingViewSet, basename='booking')
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'stats', StatsViewSet, basename='stats')

urlpatterns = [
    path('', include(router.urls)),
]