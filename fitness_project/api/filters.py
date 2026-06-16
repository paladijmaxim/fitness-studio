from django_filters import rest_framework as filters
from .models import Workout

class WorkoutFilter(filters.FilterSet):
    price_min = filters.NumberFilter(field_name='training_type__price', lookup_expr='gte')
    price_max = filters.NumberFilter(field_name='training_type__price', lookup_expr='lte')
    training_type = filters.NumberFilter(field_name='training_type__id')
    trainer = filters.NumberFilter(field_name='trainer__id')
    date_from = filters.DateTimeFilter(field_name='datetime', lookup_expr='gte')
    date_to = filters.DateTimeFilter(field_name='datetime', lookup_expr='lte')

    class Meta:
        model = Workout
        fields = ['training_type', 'trainer', 'price_min', 'price_max', 'date_from', 'date_to']