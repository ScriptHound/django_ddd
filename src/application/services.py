"""Application layer services for business logic."""
from typing import List, Optional
from uuid import UUID

from src.domain.entities import Task, TasksList, TaskStatus
from src.infrastructure.gateways.task_gateway import TaskGateway, TasksListGateway


class TaskService:
    """Service for Task business operations."""
    
    def __init__(self, task_gateway: TaskGateway):
        self.task_gateway = task_gateway
    
    def create_task(self, title: str, description: Optional[str] = None, 
                   tasks_list_id: Optional[UUID] = None) -> Task:
        """Create a new task."""
        task = Task(title=title, description=description)
        return self.task_gateway.save(task, tasks_list_id)
    
    def get_task(self, task_id: UUID) -> Optional[Task]:
        """Get task by ID."""
        return self.task_gateway.get_by_id(task_id)
    
    def get_all_tasks(self) -> List[Task]:
        """Get all tasks."""
        return self.task_gateway.get_all()
    
    def update_task_title(self, task_id: UUID, title: str) -> Optional[Task]:
        """Update task title."""
        task = self.task_gateway.get_by_id(task_id)
        if not task:
            return None
        
        updated_task = task.update_title(title)
        return self.task_gateway.save(updated_task)
    
    def update_task_description(self, task_id: UUID, description: str) -> Optional[Task]:
        """Update task description."""
        task = self.task_gateway.get_by_id(task_id)
        if not task:
            return None
        
        updated_task = task.update_description(description)
        return self.task_gateway.save(updated_task)
    
    def mark_task_in_progress(self, task_id: UUID) -> Optional[Task]:
        """Mark task as in progress."""
        task = self.task_gateway.get_by_id(task_id)
        if not task:
            return None
        
        updated_task = task.mark_in_progress()
        return self.task_gateway.save(updated_task)
    
    def mark_task_completed(self, task_id: UUID) -> Optional[Task]:
        """Mark task as completed."""
        task = self.task_gateway.get_by_id(task_id)
        if not task:
            return None
        
        updated_task = task.mark_completed()
        return self.task_gateway.save(updated_task)
    
    def delete_task(self, task_id: UUID) -> bool:
        """Delete task."""
        return self.task_gateway.delete(task_id)


class TasksListService:
    """Service for TasksList business operations."""
    
    def __init__(self, tasks_list_gateway: TasksListGateway, task_service: TaskService):
        self.tasks_list_gateway = tasks_list_gateway
        self.task_service = task_service
    
    def create_tasks_list(self, name: str, description: Optional[str] = None) -> TasksList:
        """Create a new tasks list."""
        tasks_list = TasksList(name=name, description=description)
        return self.tasks_list_gateway.save(tasks_list)
    
    def get_tasks_list(self, tasks_list_id: UUID) -> Optional[TasksList]:
        """Get tasks list by ID."""
        return self.tasks_list_gateway.get_by_id(tasks_list_id)
    
    def get_all_tasks_lists(self) -> List[TasksList]:
        """Get all tasks lists."""
        return self.tasks_list_gateway.get_all()
    
    def add_task_to_list(self, tasks_list_id: UUID, title: str, 
                        description: Optional[str] = None) -> Optional[TasksList]:
        """Add a new task to a tasks list."""
        tasks_list = self.tasks_list_gateway.get_by_id(tasks_list_id)
        if not tasks_list:
            return None
        
        # Create the task
        task = Task(title=title, description=description)
        
        # Add task to the list
        updated_tasks_list = tasks_list.add_task(task)
        
        # Save the updated tasks list
        return self.tasks_list_gateway.save(updated_tasks_list)
    
    def remove_task_from_list(self, tasks_list_id: UUID, task_id: UUID) -> Optional[TasksList]:
        """Remove a task from a tasks list."""
        tasks_list = self.tasks_list_gateway.get_by_id(tasks_list_id)
        if not tasks_list:
            return None
        
        # Remove task from the list
        updated_tasks_list = tasks_list.remove_task(task_id)
        
        # Save the updated tasks list
        return self.tasks_list_gateway.save(updated_tasks_list)
    
    def update_task_in_list(self, tasks_list_id: UUID, updated_task: Task) -> Optional[TasksList]:
        """Update a task in a tasks list."""
        tasks_list = self.tasks_list_gateway.get_by_id(tasks_list_id)
        if not tasks_list:
            return None
        
        # Update task in the list
        updated_tasks_list = tasks_list.update_task(updated_task)
        
        # Save the updated tasks list
        return self.tasks_list_gateway.save(updated_tasks_list)
    
    def get_tasks_list_statistics(self, tasks_list_id: UUID) -> Optional[dict]:
        """Get statistics for a tasks list."""
        tasks_list = self.tasks_list_gateway.get_by_id(tasks_list_id)
        if not tasks_list:
            return None
        
        return {
            'total_tasks': len(tasks_list.tasks),
            'completed_tasks': tasks_list.completed_tasks_count,
            'pending_tasks': tasks_list.pending_tasks_count,
            'in_progress_tasks': tasks_list.in_progress_tasks_count,
            'completion_percentage': (
                tasks_list.completed_tasks_count / len(tasks_list.tasks) * 100
                if tasks_list.tasks else 0
            )
        }
    
    def delete_tasks_list(self, tasks_list_id: UUID) -> bool:
        """Delete tasks list."""
        return self.tasks_list_gateway.delete(tasks_list_id)