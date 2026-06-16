from rest_framework import serializers
from django.db.models import Count, Q
from .models import User, TrainingType, TrainerProfile, Workout, Booking

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'phone']


class WorkoutSerializer(serializers.ModelSerializer):
    trainer_name = serializers.CharField(source='trainer.user.username', read_only=True)
    training_type_name = serializers.CharField(source='training_type.name', read_only=True)
    price = serializers.DecimalField(source='training_type.price', read_only=True, max_digits=10, decimal_places=2)
    current_bookings = serializers.IntegerField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)

    class Meta:
        model = Workout
        fields = ['id', 'training_type', 'training_type_name', 'trainer', 'trainer_name',
                  'datetime', 'duration_minutes', 'max_capacity', 'current_bookings',
                  'is_full', 'is_completed', 'price']


class BookingSerializer(serializers.ModelSerializer):
    workout_info = serializers.SerializerMethodField()
    client_name = serializers.CharField(source='client.username', read_only=True)

    class Meta:
        model = Booking
        fields = ['id', 'client', 'client_name', 'workout', 'workout_info', 'booking_date', 'status']

    def get_workout_info(self, obj):
        return {
            'type': obj.workout.training_type.name,
            'trainer': obj.workout.trainer.user.username,
            'datetime': obj.workout.datetime.strftime('%Y-%m-%d %H:%M'),
            'duration': obj.workout.duration_minutes,
            'price': str(obj.workout.training_type.price),
        }


class BookingCreateSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        request = self.context.get('request')
        validated_data['client'] = request.user
        return super().create(validated_data)

    class Meta:
        model = Booking
        fields = ['workout']