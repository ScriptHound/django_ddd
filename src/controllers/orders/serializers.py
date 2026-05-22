"""Serializers for the orders app."""
from rest_framework import serializers
from uuid import UUID


class TaskSerializer(serializers.Serializer):
    """Serializer for Task entity."""
    
    id = serializers.UUIDField(read_only=True)
    title = serializers.CharField(max_length=255)
    description = serializers.CharField(max_length=1000, allow_blank=True, allow_null=True, required=False)
    status = serializers.ChoiceField(
        choices=[('pending', 'Pending'), ('in_progress', 'In Progress'), ('completed', 'Completed')],
        default='pending'
    )
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    completed_at = serializers.DateTimeField(read_only=True)


class TaskCreateSerializer(serializers.Serializer):
    """Serializer for creating Task."""
    
    title = serializers.CharField(max_length=255)
    description = serializers.CharField(max_length=1000, allow_blank=True, allow_null=True, required=False)
    tasks_list_id = serializers.UUIDField(required=False, allow_null=True)


class TaskUpdateSerializer(serializers.Serializer):
    """Serializer for updating Task."""
    
    title = serializers.CharField(max_length=255, required=False)
    description = serializers.CharField(max_length=1000, allow_blank=True, allow_null=True, required=False)


class TaskStatusUpdateSerializer(serializers.Serializer):
    """Serializer for updating Task status."""
    
    status = serializers.ChoiceField(
        choices=[('pending', 'Pending'), ('in_progress', 'In Progress'), ('completed', 'Completed')]
    )


class TasksListSerializer(serializers.Serializer):
    """Serializer for TasksList entity."""
    
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=255)
    description = serializers.CharField(max_length=1000, allow_blank=True, allow_null=True, required=False)
    tasks = TaskSerializer(many=True, read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class TasksListCreateSerializer(serializers.Serializer):
    """Serializer for creating TasksList."""
    
    name = serializers.CharField(max_length=255)
    description = serializers.CharField(max_length=1000, allow_blank=True, allow_null=True, required=False)


class TasksListUpdateSerializer(serializers.Serializer):
    """Serializer for updating TasksList."""
    
    name = serializers.CharField(max_length=255, required=False)
    description = serializers.CharField(max_length=1000, allow_blank=True, allow_null=True, required=False)


class AddTaskToListSerializer(serializers.Serializer):
    """Serializer for adding task to tasks list."""
    
    title = serializers.CharField(max_length=255)
    description = serializers.CharField(max_length=1000, allow_blank=True, allow_null=True, required=False)


class TasksListStatisticsSerializer(serializers.Serializer):
    """Serializer for TasksList statistics."""
    
    total_tasks = serializers.IntegerField()
    completed_tasks = serializers.IntegerField()
    pending_tasks = serializers.IntegerField()
    in_progress_tasks = serializers.IntegerField()
    completion_percentage = serializers.FloatField()