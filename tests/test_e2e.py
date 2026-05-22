"""End-to-end tests for the TODO Django DDD application."""
import json
import pytest
import requests
from uuid import UUID


# Test configuration
BASE_URL = "http://localhost:7777/api"


class TestTasksListE2E:
    """E2E tests for TasksList endpoints."""
    
    def test_create_tasks_list(self):
        """Test creating a new tasks list."""
        data = {
            "name": "My Test List",
            "description": "A test tasks list"
        }
        
        response = requests.post(f"{BASE_URL}/tasks-lists/", json=data)
        
        assert response.status_code == 201
        response_data = response.json()
        assert response_data["name"] == "My Test List"
        assert response_data["description"] == "A test tasks list"
        assert "id" in response_data
        assert response_data["tasks"] == []
        
        # Store the ID for cleanup
        self.tasks_list_id = response_data["id"]
    
    def test_get_all_tasks_lists(self):
        """Test retrieving all tasks lists."""
        response = requests.get(f"{BASE_URL}/tasks-lists/")
        
        assert response.status_code == 200
        response_data = response.json()
        assert isinstance(response_data, list)
    
    def test_get_tasks_list_by_id(self):
        """Test retrieving a specific tasks list by ID."""
        # First create a tasks list
        data = {
            "name": "Test Get List",
            "description": "Test description"
        }
        create_response = requests.post(f"{BASE_URL}/tasks-lists/", json=data)
        assert create_response.status_code == 201
        tasks_list_id = create_response.json()["id"]
        
        # Get the tasks list by ID
        response = requests.get(f"{BASE_URL}/tasks-lists/{tasks_list_id}/")
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["id"] == tasks_list_id
        assert response_data["name"] == "Test Get List"
    
    def test_add_task_to_list(self):
        """Test adding a task to a tasks list."""
        # First create a tasks list
        list_data = {
            "name": "List for Tasks",
            "description": "A list to add tasks to"
        }
        list_response = requests.post(f"{BASE_URL}/tasks-lists/", json=list_data)
        assert list_response.status_code == 201
        tasks_list_id = list_response.json()["id"]
        
        # Add a task to the list
        task_data = {
            "title": "Test Task",
            "description": "A test task description"
        }
        response = requests.post(f"{BASE_URL}/tasks-lists/{tasks_list_id}/add_task/", json=task_data)
        
        assert response.status_code == 200
        response_data = response.json()
        assert len(response_data["tasks"]) == 1
        assert response_data["tasks"][0]["title"] == "Test Task"
        assert response_data["tasks"][0]["status"] == "pending"
    
    def test_get_tasks_list_statistics(self):
        """Test getting statistics for a tasks list."""
        # First create a tasks list with some tasks
        list_data = {
            "name": "Stats Test List",
            "description": "A list for testing statistics"
        }
        list_response = requests.post(f"{BASE_URL}/tasks-lists/", json=list_data)
        assert list_response.status_code == 201
        tasks_list_id = list_response.json()["id"]
        
        # Add multiple tasks
        for i in range(3):
            task_data = {
                "title": f"Task {i+1}",
                "description": f"Description for task {i+1}"
            }
            requests.post(f"{BASE_URL}/tasks-lists/{tasks_list_id}/add_task/", json=task_data)
        
        # Get statistics
        response = requests.get(f"{BASE_URL}/tasks-lists/{tasks_list_id}/statistics/")
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["total_tasks"] == 3
        assert response_data["pending_tasks"] == 3
        assert response_data["completed_tasks"] == 0
        assert response_data["in_progress_tasks"] == 0
        assert response_data["completion_percentage"] == 0.0
    
    def test_delete_tasks_list(self):
        """Test deleting a tasks list."""
        # First create a tasks list
        data = {
            "name": "List to Delete",
            "description": "This list will be deleted"
        }
        create_response = requests.post(f"{BASE_URL}/tasks-lists/", json=data)
        assert create_response.status_code == 201
        tasks_list_id = create_response.json()["id"]
        
        # Delete the tasks list
        response = requests.delete(f"{BASE_URL}/tasks-lists/{tasks_list_id}/")
        
        assert response.status_code == 204
        
        # Verify it's deleted
        get_response = requests.get(f"{BASE_URL}/tasks-lists/{tasks_list_id}/")
        assert get_response.status_code == 404


class TestTasksE2E:
    """E2E tests for Task endpoints."""
    
    def test_create_task(self):
        """Test creating a new task."""
        data = {
            "title": "My Test Task",
            "description": "A test task description"
        }
        
        response = requests.post(f"{BASE_URL}/tasks/", json=data)
        
        assert response.status_code == 201
        response_data = response.json()
        assert response_data["title"] == "My Test Task"
        assert response_data["description"] == "A test task description"
        assert response_data["status"] == "pending"
        assert "id" in response_data
        assert "created_at" in response_data
    
    def test_get_all_tasks(self):
        """Test retrieving all tasks."""
        response = requests.get(f"{BASE_URL}/tasks/")
        
        assert response.status_code == 200
        response_data = response.json()
        assert isinstance(response_data, list)
    
    def test_get_task_by_id(self):
        """Test retrieving a specific task by ID."""
        # First create a task
        data = {
            "title": "Test Get Task",
            "description": "Test description"
        }
        create_response = requests.post(f"{BASE_URL}/tasks/", json=data)
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]
        
        # Get the task by ID
        response = requests.get(f"{BASE_URL}/tasks/{task_id}/")
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["id"] == task_id
        assert response_data["title"] == "Test Get Task"
    
    def test_update_task_title(self):
        """Test updating task title."""
        # First create a task
        data = {
            "title": "Original Title",
            "description": "Test description"
        }
        create_response = requests.post(f"{BASE_URL}/tasks/", json=data)
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]
        
        # Update the task title
        update_data = {"title": "Updated Title"}
        response = requests.patch(f"{BASE_URL}/tasks/{task_id}/", json=update_data)
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["title"] == "Updated Title"
        assert response_data["description"] == "Test description"
    
    def test_update_task_status(self):
        """Test updating task status."""
        # First create a task
        data = {
            "title": "Status Test Task",
            "description": "Test description"
        }
        create_response = requests.post(f"{BASE_URL}/tasks/", json=data)
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]
        
        # Mark task as in progress
        status_data = {"status": "in_progress"}
        response = requests.patch(f"{BASE_URL}/tasks/{task_id}/update_status/", json=status_data)
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["status"] == "in_progress"
        assert response_data["updated_at"] is not None
        
        # Mark task as completed
        status_data = {"status": "completed"}
        response = requests.patch(f"{BASE_URL}/tasks/{task_id}/update_status/", json=status_data)
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["status"] == "completed"
        assert response_data["completed_at"] is not None
    
    def test_delete_task(self):
        """Test deleting a task."""
        # First create a task
        data = {
            "title": "Task to Delete",
            "description": "This task will be deleted"
        }
        create_response = requests.post(f"{BASE_URL}/tasks/", json=data)
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]
        
        # Delete the task
        response = requests.delete(f"{BASE_URL}/tasks/{task_id}/")
        
        assert response.status_code == 204
        
        # Verify it's deleted
        get_response = requests.get(f"{BASE_URL}/tasks/{task_id}/")
        assert get_response.status_code == 404


class TestIntegratedWorkflowE2E:
    """E2E tests for integrated workflows."""
    
    def test_complete_todo_workflow(self):
        """Test a complete TODO workflow: create list, add tasks, update statuses, get stats."""
        # 1. Create a tasks list
        list_data = {
            "name": "Project Tasks",
            "description": "Tasks for my project"
        }
        list_response = requests.post(f"{BASE_URL}/tasks-lists/", json=list_data)
        assert list_response.status_code == 201
        tasks_list_id = list_response.json()["id"]
        
        # 2. Add multiple tasks to the list
        task_ids = []
        for i in range(5):
            task_data = {
                "title": f"Project Task {i+1}",
                "description": f"Description for project task {i+1}"
            }
            task_response = requests.post(f"{BASE_URL}/tasks-lists/{tasks_list_id}/add_task/", json=task_data)
            assert task_response.status_code == 200
            tasks = task_response.json()["tasks"]
            task_ids.append(tasks[-1]["id"])  # Get the ID of the newly added task
        
        # 3. Update some tasks to different statuses
        # Mark 2 tasks as in progress
        for i in range(2):
            status_data = {"status": "in_progress"}
            response = requests.patch(f"{BASE_URL}/tasks/{task_ids[i]}/update_status/", json=status_data)
            assert response.status_code == 200
        
        # Mark 1 task as completed
        status_data = {"status": "completed"}
        response = requests.patch(f"{BASE_URL}/tasks/{task_ids[2]}/update_status/", json=status_data)
        assert response.status_code == 200
        
        # 4. Get updated statistics
        stats_response = requests.get(f"{BASE_URL}/tasks-lists/{tasks_list_id}/statistics/")
        assert stats_response.status_code == 200
        stats = stats_response.json()
        
        assert stats["total_tasks"] == 5
        assert stats["pending_tasks"] == 2
        assert stats["in_progress_tasks"] == 2
        assert stats["completed_tasks"] == 1
        assert stats["completion_percentage"] == 20.0
        
        # 5. Remove a task from the list
        remove_data = {"task_id": task_ids[0]}
        remove_response = requests.delete(f"{BASE_URL}/tasks-lists/{tasks_list_id}/remove_task/", json=remove_data)
        assert remove_response.status_code == 200
        
        # 6. Verify final statistics
        final_stats_response = requests.get(f"{BASE_URL}/tasks-lists/{tasks_list_id}/statistics/")
        assert final_stats_response.status_code == 200
        final_stats = final_stats_response.json()
        assert final_stats["total_tasks"] == 4


class TestErrorHandlingE2E:
    """E2E tests for error handling."""
    
    def test_invalid_uuid(self):
        """Test handling of invalid UUIDs."""
        response = requests.get(f"{BASE_URL}/tasks/invalid-uuid/")
        assert response.status_code == 400
        assert "Invalid UUID" in response.json()["detail"]
    
    def test_nonexistent_task(self):
        """Test handling of nonexistent tasks."""
        fake_uuid = "123e4567-e89b-12d3-a456-426614174000"
        response = requests.get(f"{BASE_URL}/tasks/{fake_uuid}/")
        assert response.status_code == 404
        assert "Not found" in response.json()["detail"]
    
    def test_nonexistent_tasks_list(self):
        """Test handling of nonexistent tasks lists."""
        fake_uuid = "123e4567-e89b-12d3-a456-426614174000"
        response = requests.get(f"{BASE_URL}/tasks-lists/{fake_uuid}/")
        assert response.status_code == 404
        assert "Not found" in response.json()["detail"]
    
    def test_invalid_task_data(self):
        """Test handling of invalid task data."""
        # Missing required title field
        data = {"description": "Task without title"}
        response = requests.post(f"{BASE_URL}/tasks/", json=data)
        assert response.status_code == 400
    
    def test_invalid_status_transition(self):
        """Test handling of invalid status values."""
        # First create a task
        data = {
            "title": "Test Task",
            "description": "Test description"
        }
        create_response = requests.post(f"{BASE_URL}/tasks/", json=data)
        task_id = create_response.json()["id"]
        
        # Try to set invalid status
        status_data = {"status": "invalid_status"}
        response = requests.patch(f"{BASE_URL}/tasks/{task_id}/update_status/", json=status_data)
        assert response.status_code == 400