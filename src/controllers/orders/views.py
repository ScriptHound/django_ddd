"""API views for TODO operations."""
from uuid import UUID
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from src.application.services import TaskService, TasksListService
from src.infrastructure.gateways.task_gateway import TaskGateway, TasksListGateway
from src.domain.entities import Task, TasksList
from .serializers import (
    TaskSerializer, TaskCreateSerializer, TaskUpdateSerializer, TaskStatusUpdateSerializer,
    TasksListSerializer, TasksListCreateSerializer, TasksListUpdateSerializer,
    AddTaskToListSerializer, TasksListStatisticsSerializer
)


class TaskViewSet(ViewSet):
    """ViewSet for Task operations."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.task_service = TaskService(TaskGateway())
    
    def list(self, request):
        """Get all tasks."""
        tasks = self.task_service.get_all_tasks()
        serializer = TaskSerializer(tasks, many=True)
        return Response(serializer.data)
    
    def create(self, request):
        """Create a new task."""
        serializer = TaskCreateSerializer(data=request.data)
        if serializer.is_valid():
            task = self.task_service.create_task(
                title=serializer.validated_data['title'],
                description=serializer.validated_data.get('description'),
                tasks_list_id=serializer.validated_data.get('tasks_list_id')
            )
            response_serializer = TaskSerializer(task)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def retrieve(self, request, pk=None):
        """Get a specific task."""
        try:
            task_id = UUID(pk)
            task = self.task_service.get_task(task_id)
            if task:
                serializer = TaskSerializer(task)
                return Response(serializer.data)
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        except ValueError:
            return Response({'detail': 'Invalid UUID.'}, status=status.HTTP_400_BAD_REQUEST)
    
    def partial_update(self, request, pk=None):
        """Update a task partially."""
        try:
            task_id = UUID(pk)
            serializer = TaskUpdateSerializer(data=request.data)
            if serializer.is_valid():
                updated_task = None
                
                if 'title' in serializer.validated_data:
                    updated_task = self.task_service.update_task_title(
                        task_id, serializer.validated_data['title']
                    )
                
                if 'description' in serializer.validated_data:
                    updated_task = self.task_service.update_task_description(
                        task_id, serializer.validated_data['description']
                    )
                
                if updated_task:
                    response_serializer = TaskSerializer(updated_task)
                    return Response(response_serializer.data)
                return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except ValueError:
            return Response({'detail': 'Invalid UUID.'}, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, pk=None):
        """Delete a task."""
        try:
            task_id = UUID(pk)
            if self.task_service.delete_task(task_id):
                return Response(status=status.HTTP_204_NO_CONTENT)
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        except ValueError:
            return Response({'detail': 'Invalid UUID.'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['patch'])
    def update_status(self, request, pk=None):
        """Update task status."""
        try:
            task_id = UUID(pk)
            serializer = TaskStatusUpdateSerializer(data=request.data)
            if serializer.is_valid():
                status_value = serializer.validated_data['status']
                
                if status_value == 'in_progress':
                    updated_task = self.task_service.mark_task_in_progress(task_id)
                elif status_value == 'completed':
                    updated_task = self.task_service.mark_task_completed(task_id)
                else:
                    return Response({'detail': 'Invalid status transition.'}, 
                                  status=status.HTTP_400_BAD_REQUEST)
                
                if updated_task:
                    response_serializer = TaskSerializer(updated_task)
                    return Response(response_serializer.data)
                return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except ValueError:
            return Response({'detail': 'Invalid UUID.'}, status=status.HTTP_400_BAD_REQUEST)


class TasksListViewSet(ViewSet):
    """ViewSet for TasksList operations."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        task_gateway = TaskGateway()
        self.task_service = TaskService(task_gateway)
        self.tasks_list_service = TasksListService(TasksListGateway(), self.task_service)
    
    def list(self, request):
        """Get all tasks lists."""
        tasks_lists = self.tasks_list_service.get_all_tasks_lists()
        serializer = TasksListSerializer(tasks_lists, many=True)
        return Response(serializer.data)
    
    def create(self, request):
        """Create a new tasks list."""
        serializer = TasksListCreateSerializer(data=request.data)
        if serializer.is_valid():
            tasks_list = self.tasks_list_service.create_tasks_list(
                name=serializer.validated_data['name'],
                description=serializer.validated_data.get('description')
            )
            response_serializer = TasksListSerializer(tasks_list)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def retrieve(self, request, pk=None):
        """Get a specific tasks list."""
        try:
            tasks_list_id = UUID(pk)
            tasks_list = self.tasks_list_service.get_tasks_list(tasks_list_id)
            if tasks_list:
                serializer = TasksListSerializer(tasks_list)
                return Response(serializer.data)
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        except ValueError:
            return Response({'detail': 'Invalid UUID.'}, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, pk=None):
        """Delete a tasks list."""
        try:
            tasks_list_id = UUID(pk)
            if self.tasks_list_service.delete_tasks_list(tasks_list_id):
                return Response(status=status.HTTP_204_NO_CONTENT)
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        except ValueError:
            return Response({'detail': 'Invalid UUID.'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def add_task(self, request, pk=None):
        """Add a task to the tasks list."""
        try:
            tasks_list_id = UUID(pk)
            serializer = AddTaskToListSerializer(data=request.data)
            if serializer.is_valid():
                updated_tasks_list = self.tasks_list_service.add_task_to_list(
                    tasks_list_id=tasks_list_id,
                    title=serializer.validated_data['title'],
                    description=serializer.validated_data.get('description')
                )
                if updated_tasks_list:
                    response_serializer = TasksListSerializer(updated_tasks_list)
                    return Response(response_serializer.data)
                return Response({'detail': 'Tasks list not found.'}, status=status.HTTP_404_NOT_FOUND)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except ValueError:
            return Response({'detail': 'Invalid UUID.'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['delete'])
    def remove_task(self, request, pk=None):
        """Remove a task from the tasks list."""
        try:
            tasks_list_id = UUID(pk)
            task_id = UUID(request.data.get('task_id'))
            
            updated_tasks_list = self.tasks_list_service.remove_task_from_list(
                tasks_list_id=tasks_list_id,
                task_id=task_id
            )
            if updated_tasks_list:
                response_serializer = TasksListSerializer(updated_tasks_list)
                return Response(response_serializer.data)
            return Response({'detail': 'Tasks list not found.'}, status=status.HTTP_404_NOT_FOUND)
        except (ValueError, KeyError):
            return Response({'detail': 'Invalid UUID or missing task_id.'}, 
                          status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        """Get statistics for the tasks list."""
        try:
            tasks_list_id = UUID(pk)
            stats = self.tasks_list_service.get_tasks_list_statistics(tasks_list_id)
            if stats:
                serializer = TasksListStatisticsSerializer(stats)
                return Response(serializer.data)
            return Response({'detail': 'Tasks list not found.'}, status=status.HTTP_404_NOT_FOUND)
        except ValueError:
            return Response({'detail': 'Invalid UUID.'}, status=status.HTTP_400_BAD_REQUEST)
