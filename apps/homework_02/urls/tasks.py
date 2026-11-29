from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework.permissions import AllowAny

from drf_yasg.views import get_schema_view
from drf_yasg import openapi

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from apps.homework_02.views import (
    TaskListCreateView,
    TaskDetailUpdateDeleteView,
    SubTaskListCreateView,
    SubTaskDetailUpdateDeleteView,
    get_task_statistics,
    CategoryViewSet,
    MyTasksView,
    RegisterView,
    LoginView,
    RefreshView,
    LogoutView,

)


schema_view = get_schema_view(
    openapi.Info(
        title="Task Manager API",
        default_version='v1',
    ),
    public=True,
    permission_classes=[AllowAny],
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
    path(
        'token/',
        TokenObtainPairView.as_view(),
        name='token_obtain_pair'
    ),

    path(
        'token/refresh/',
        TokenRefreshView.as_view(),
        name='token_refresh'
    ),
    path(
        'tasks/my/',
        MyTasksView.as_view(),
        name='my-tasks'
    ),

    path(
        'swagger/',
        schema_view.with_ui('swagger', cache_timeout=0),
        name='swagger'
    ),

    path(
        'redoc/',
        schema_view.with_ui('redoc', cache_timeout=0),
        name='redoc'
    ),
    path(
        'register/',
        RegisterView.as_view(),
        name='register'
    ),
    path('login/', LoginView.as_view(), name='login'),
    path('refresh/', RefreshView.as_view(), name='refresh'),
    path('logout/', LogoutView.as_view(), name='logout'),
]
router = DefaultRouter()
router.register('categories', CategoryViewSet)

urlpatterns += router.urls