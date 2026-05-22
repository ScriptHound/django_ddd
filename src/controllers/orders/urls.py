"""URL configuration for orders app."""
from rest_framework.routers import DefaultRouter
from django.urls import path, include

from .views import TaskViewSet, TasksListViewSet

# Create router and register viewsets
router = DefaultRouter()
router.register(r'tasks', TaskViewSet, basename='task')
router.register(r'tasks-lists', TasksListViewSet, basename='taskslist')

urlpatterns = [
    path('api/', include(router.urls)),
]