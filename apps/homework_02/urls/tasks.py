from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.homework_02.views import (
    TaskListCreateView,
    TaskDetailUpdateDeleteView,
    SubTaskListCreateView,
    SubTaskDetailUpdateDeleteView,
    get_task_statistics,
    CategoryViewSet
)


urlpatterns = [
    path(
        'addtask/',
        TaskListCreateView.as_view(),
        name='post_task'
    ),

    path(
        'tasks/',
        TaskListCreateView.as_view(),
        name='task-list-by-weekday'
    ),

    path(
        'task/<int:pk>/',
        TaskDetailUpdateDeleteView.as_view(),
        name='get_tasks'
    ),

    path(
        'task-statistics/',
        get_task_statistics,
        name='get_task_statistics'
    ),

    path(
        'subtasks/',
        SubTaskListCreateView.as_view(),
        name='subtask-list-create'
    ),

    path(
        'subtasks/<int:pk>/',
        SubTaskDetailUpdateDeleteView.as_view(),
        name='subtask-detail-update-delete'
    ),
]
router = DefaultRouter()
router.register('categories', CategoryViewSet)

urlpatterns += router.urls