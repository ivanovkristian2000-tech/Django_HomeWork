from django.utils import timezone
from django.db.models.functions import ExtractWeekDay
from django.db.models import Count
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination

from .models import Task, SubTask
from .serializers import (
    TaskSerializer,
    SubTaskSerializer,
    SubTaskCreateSerializer,

)


@api_view(['POST'])
def post_task(request):
    serializer = TaskSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def get_task_list(request):
    try:
        tasks = Task.objects.all()
    except Task.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    serializer = TaskSerializer(tasks, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_tasks(request, pk):
    try:
        task = Task.objects.get(pk=pk)
    except Task.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    serializer = TaskSerializer(task)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_task_statistics(request):
    all_tasks_count = Task.objects.all().count()
    status_count = Task.objects.values('status').annotate(count=Count('id'))
    overdue_count = Task.objects.filter(deadline__lt=timezone.now()).count()
    return Response({
        'all_tasks_count': all_tasks_count,
        'status_count': status_count,
        'overdue_count': overdue_count,
    })


class SubTaskListCreateView(APIView, PageNumberPagination):

    page_size = 5

    def get(self, request):
        subtasks = SubTask.objects.all().order_by('-created_at')

        task_title = request.query_params.get('task_title')
        subtask_status = request.query_params.get('status')

        if task_title:
            subtasks = subtasks.filter(task__title=task_title)

        if subtask_status:
            subtasks = subtasks.filter(status=subtask_status)

        results = self.paginate_queryset(
            subtasks,
            request,
            view=self
        )

        serializer = SubTaskSerializer(results, many=True)

        return self.get_paginated_response(serializer.data)

    def post(self, request):
        serializer = SubTaskCreateSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class SubTaskDetailUpdateDeleteView(APIView):

    def get(self, request, pk):
        try:
            subtask = SubTask.objects.get(pk=pk)
        except SubTask.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = SubTaskCreateSerializer(subtask)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        try:
            subtask = SubTask.objects.get(pk=pk)
        except SubTask.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = SubTaskCreateSerializer(subtask, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        subtask = SubTask.objects.get(pk=pk)
        subtask.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TaskListByWeekdayView(APIView):

    def get(self, request):
        tasks = Task.objects.all()

        weekday = request.query_params.get('weekday')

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
                return Response(
                    {'error': 'Некорректный день недели'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            tasks = tasks.annotate(
                weekday=ExtractWeekDay('deadline')
            ).filter(weekday=weekday_number)

        serializer = TaskSerializer(tasks, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
