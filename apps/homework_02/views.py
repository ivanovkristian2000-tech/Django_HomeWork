from django.utils import timezone
from django.db.models.functions import ExtractWeekDay
from django.db.models import Count
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from .models import Category
from .serializers import CategoryCreateSerializer

from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import generics, filters
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated

from .permissions import IsOwnerOrReadOnly
from .models import Task, SubTask
from .serializers import (
    TaskCreateSerializer,
    TaskDetailSerializer,
    SubTaskSerializer,
    SubTaskCreateSerializer,
)


class TaskListCreateView(generics.ListCreateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskCreateSerializer

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = ['status', 'deadline']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def get_queryset(self):
        queryset = super().get_queryset()

        weekday = self.request.query_params.get('weekday')

        weekdays = {
            'воскресенье': 1,
            'понедельник': 2,
            'вторник': 3,
            'среда': 4,
            'четверг': 5,
            'пятница': 6,
            'суббота': 7,
        }

        if weekday:
            weekday_number = weekdays.get(weekday.lower())

            if weekday_number is None:
                raise ValidationError(
                    {'error': 'Некорректный день недели'}
                )

            queryset = queryset.annotate(
                weekday=ExtractWeekDay('deadline')
            ).filter(weekday=weekday_number)


        return queryset


class TaskDetailUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Task.objects.all()
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return TaskDetailSerializer

        return TaskCreateSerializer


class SubTaskListCreateView(generics.ListCreateAPIView):
    queryset = SubTask.objects.all()

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = ['status', 'deadline']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return SubTaskCreateSerializer

        return SubTaskSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        task_title = self.request.query_params.get('task_title')

        if task_title:
            queryset = queryset.filter(task__title=task_title)

        return queryset


class SubTaskDetailUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SubTask.objects.all()
    serializer_class = SubTaskCreateSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]


@api_view(['GET'])
def get_task_statistics(request):
    all_tasks_count = Task.objects.all().count()

    status_count = Task.objects.values('status').annotate(
        count=Count('id')
    )

    overdue_count = Task.objects.filter(
        deadline__lt=timezone.now()
    ).count()

    return Response({
        'all_tasks_count': all_tasks_count,
        'status_count': status_count,
        'overdue_count': overdue_count,
    })


class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategoryCreateSerializer

    @action(detail=True, methods=['get'])
    def count_tasks(self, request, pk=None):
        category = self.get_object()

        return Response({
            'count_tasks': category.tasks.count()
        })


class MyTasksView(generics.ListAPIView):
    queryset = Task.objects.none()
    serializer_class = TaskCreateSerializer

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Task.objects.none()

        return Task.objects.filter(owner=self.request.user)
