"""Django models for TODO application persistence layer."""
import uuid
from django.db import models


class TaskModel(models.Model):
    """Django model for Task entity persistence."""
    
    class TaskStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(max_length=1000, blank=True, null=True)
    status = models.CharField(
        max_length=20,
        choices=TaskStatus.choices,
        default=TaskStatus.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    tasks_list = models.ForeignKey(
        'TasksListModel',
        on_delete=models.CASCADE,
        related_name='tasks',
        blank=True,
        null=True
    )
    
    class Meta:
        db_table = 'tasks'
        ordering = ['created_at']
    
    def __str__(self):
        return f"Task: {self.title} ({self.status})"


class TasksListModel(models.Model):
    """Django model for TasksList entity persistence."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    description = models.TextField(max_length=1000, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'tasks_lists'
        ordering = ['created_at']
    
    def __str__(self):
        return f"TasksList: {self.name}"