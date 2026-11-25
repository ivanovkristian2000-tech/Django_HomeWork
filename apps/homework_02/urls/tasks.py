from django.urls import path

from apps.homework_02.views import (
    post_task,
    get_task_list,
    get_tasks,
    get_task_statistics,
    TaskListByWeekdayView,
    SubTaskListCreateView,
    SubTaskDetailUpdateDeleteView,
)


urlpatterns = [
    path(
        'addtask/',
        post_task,
        name='post_task'
    ),

    path(
        'tasks/',
        TaskListByWeekdayView.as_view(),
        name='task-list-by-weekday'
    ),

    path(
        'task/<int:pk>/',
        get_tasks,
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


