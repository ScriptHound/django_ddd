"""Domain entities for TODO application."""
from datetime import datetime
from enum import Enum
from typing import Optional, List
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """Task status enumeration."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress" 
    COMPLETED = "completed"


class Task(BaseModel):
    """Task domain entity."""
    id: UUID = Field(default_factory=uuid4)
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    
    def mark_in_progress(self) -> "Task":
        """Mark task as in progress."""
        return self.model_copy(update={
            "status": TaskStatus.IN_PROGRESS,
            "updated_at": datetime.now()
        })
    
    def mark_completed(self) -> "Task":
        """Mark task as completed."""
        return self.model_copy(update={
            "status": TaskStatus.COMPLETED,
            "updated_at": datetime.now(),
            "completed_at": datetime.now()
        })
    
    def update_title(self, title: str) -> "Task":
        """Update task title."""
        return self.model_copy(update={
            "title": title,
            "updated_at": datetime.now()
        })
    
    def update_description(self, description: str) -> "Task":
        """Update task description."""
        return self.model_copy(update={
            "description": description,
            "updated_at": datetime.now()
        })


class TasksList(BaseModel):
    """TasksList domain entity."""
    id: UUID = Field(default_factory=uuid4)
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    tasks: List[Task] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = Field(default=None)
    
    def add_task(self, task: Task) -> "TasksList":
        """Add a task to the list."""
        new_tasks = self.tasks + [task]
        return self.model_copy(update={
            "tasks": new_tasks,
            "updated_at": datetime.now()
        })
    
    def remove_task(self, task_id: UUID) -> "TasksList":
        """Remove a task from the list."""
        new_tasks = [task for task in self.tasks if task.id != task_id]
        return self.model_copy(update={
            "tasks": new_tasks,
            "updated_at": datetime.now()
        })
    
    def update_task(self, updated_task: Task) -> "TasksList":
        """Update a task in the list."""
        new_tasks = []
        for task in self.tasks:
            if task.id == updated_task.id:
                new_tasks.append(updated_task)
            else:
                new_tasks.append(task)
        
        return self.model_copy(update={
            "tasks": new_tasks,
            "updated_at": datetime.now()
        })
    
    def get_task_by_id(self, task_id: UUID) -> Optional[Task]:
        """Get task by ID."""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None
    
    @property
    def completed_tasks_count(self) -> int:
        """Get count of completed tasks."""
        return sum(1 for task in self.tasks if task.status == TaskStatus.COMPLETED)
    
    @property
    def pending_tasks_count(self) -> int:
        """Get count of pending tasks."""
        return sum(1 for task in self.tasks if task.status == TaskStatus.PENDING)
    
    @property
    def in_progress_tasks_count(self) -> int:
        """Get count of in progress tasks."""
        return sum(1 for task in self.tasks if task.status == TaskStatus.IN_PROGRESS)