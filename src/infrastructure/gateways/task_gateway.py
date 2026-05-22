"""Task gateway for database operations."""
from typing import List, Optional
from uuid import UUID

from src.domain.entities import Task, TaskStatus, TasksList
from src.infrastructure.db.models import TaskModel, TasksListModel


class TaskGateway:
    """Gateway for Task database operations."""
    
    @staticmethod
    def _model_to_domain(task_model: TaskModel) -> Task:
        """Convert TaskModel to Task domain entity."""
        return Task(
            id=task_model.id,
            title=task_model.title,
            description=task_model.description,
            status=TaskStatus(task_model.status),
            created_at=task_model.created_at,
            updated_at=task_model.updated_at,
            completed_at=task_model.completed_at,
        )
    
    @staticmethod
    def _domain_to_model_data(task: Task) -> dict:
        """Convert Task domain entity to model data dict."""
        return {
            'id': task.id,
            'title': task.title,
            'description': task.description,
            'status': task.status.value,
            'created_at': task.created_at,
            'updated_at': task.updated_at,
            'completed_at': task.completed_at,
        }
    
    def get_by_id(self, task_id: UUID) -> Optional[Task]:
        """Get task by ID."""
        try:
            task_model = TaskModel.objects.get(id=task_id)
            return self._model_to_domain(task_model)
        except TaskModel.DoesNotExist:
            return None
    
    def get_all(self) -> List[Task]:
        """Get all tasks."""
        task_models = TaskModel.objects.all()
        return [self._model_to_domain(task_model) for task_model in task_models]
    
    def get_by_tasks_list_id(self, tasks_list_id: UUID) -> List[Task]:
        """Get tasks by tasks list ID."""
        task_models = TaskModel.objects.filter(tasks_list_id=tasks_list_id)
        return [self._model_to_domain(task_model) for task_model in task_models]
    
    def save(self, task: Task, tasks_list_id: Optional[UUID] = None) -> Task:
        """Save task to database."""
        data = self._domain_to_model_data(task)
        
        if tasks_list_id:
            data['tasks_list_id'] = tasks_list_id
        
        task_model, created = TaskModel.objects.update_or_create(
            id=task.id,
            defaults=data
        )
        
        return self._model_to_domain(task_model)
    
    def delete(self, task_id: UUID) -> bool:
        """Delete task by ID."""
        try:
            task_model = TaskModel.objects.get(id=task_id)
            task_model.delete()
            return True
        except TaskModel.DoesNotExist:
            return False


class TasksListGateway:
    """Gateway for TasksList database operations."""
    
    def __init__(self):
        self.task_gateway = TaskGateway()
    
    def _model_to_domain(self, tasks_list_model: TasksListModel) -> TasksList:
        """Convert TasksListModel to TasksList domain entity."""
        tasks = self.task_gateway.get_by_tasks_list_id(tasks_list_model.id)
        
        return TasksList(
            id=tasks_list_model.id,
            name=tasks_list_model.name,
            description=tasks_list_model.description,
            tasks=tasks,
            created_at=tasks_list_model.created_at,
            updated_at=tasks_list_model.updated_at,
        )
    
    def _domain_to_model_data(self, tasks_list: TasksList) -> dict:
        """Convert TasksList domain entity to model data dict."""
        return {
            'id': tasks_list.id,
            'name': tasks_list.name,
            'description': tasks_list.description,
            'created_at': tasks_list.created_at,
            'updated_at': tasks_list.updated_at,
        }
    
    def get_by_id(self, tasks_list_id: UUID) -> Optional[TasksList]:
        """Get tasks list by ID."""
        try:
            tasks_list_model = TasksListModel.objects.get(id=tasks_list_id)
            return self._model_to_domain(tasks_list_model)
        except TasksListModel.DoesNotExist:
            return None
    
    def get_all(self) -> List[TasksList]:
        """Get all tasks lists."""
        tasks_list_models = TasksListModel.objects.all()
        return [self._model_to_domain(tasks_list_model) for tasks_list_model in tasks_list_models]
    
    def save(self, tasks_list: TasksList) -> TasksList:
        """Save tasks list to database."""
        data = self._domain_to_model_data(tasks_list)
        
        tasks_list_model, created = TasksListModel.objects.update_or_create(
            id=tasks_list.id,
            defaults=data
        )
        
        # Get current task IDs in the domain entity
        current_task_ids = {task.id for task in tasks_list.tasks}
        
        # Get existing task IDs in the database for this list
        existing_task_models = TaskModel.objects.filter(tasks_list_id=tasks_list.id)
        existing_task_ids = {task.id for task in existing_task_models}
        
        # Delete tasks that are no longer in the domain entity
        tasks_to_delete = existing_task_ids - current_task_ids
        if tasks_to_delete:
            TaskModel.objects.filter(id__in=tasks_to_delete).delete()
        
        # Save all tasks in the list
        for task in tasks_list.tasks:
            self.task_gateway.save(task, tasks_list.id)
        
        return self._model_to_domain(tasks_list_model)
    
    def delete(self, tasks_list_id: UUID) -> bool:
        """Delete tasks list by ID."""
        try:
            tasks_list_model = TasksListModel.objects.get(id=tasks_list_id)
            tasks_list_model.delete()  # Cascade will delete related tasks
            return True
        except TasksListModel.DoesNotExist:
            return False