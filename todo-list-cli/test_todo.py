#!/usr/bin/env python3
"""
Unit tests for the Todo List CLI application.

These tests verify the core functionality of the TodoList class and Task model.
"""

import json
import os
import tempfile
import unittest
from datetime import datetime
from unittest.mock import patch, MagicMock

from todo import TodoList, Task, Priority


class TestPriority(unittest.TestCase):
    """Tests for the Priority enum."""

    def test_priority_values(self):
        """Test that priority enum has the correct values."""
        self.assertEqual(Priority.LOW.value, "low")
        self.assertEqual(Priority.MEDIUM.value, "medium")
        self.assertEqual(Priority.HIGH.value, "high")

    def test_priority_from_string(self):
        """Test creating priority from string."""
        self.assertEqual(Priority("low"), Priority.LOW)
        self.assertEqual(Priority("medium"), Priority.MEDIUM)
        self.assertEqual(Priority("high"), Priority.HIGH)

    def test_invalid_priority_string(self):
        """Test that invalid priority string raises ValueError."""
        with self.assertRaises(ValueError):
            Priority("invalid")


class TestTask(unittest.TestCase):
    """Tests for the Task dataclass."""

    def test_create_task(self):
        """Test creating a basic task."""
        task = Task(
            id=1,
            description="Test task",
            priority=Priority.MEDIUM,
            due_date=None,
            completed=False,
            created_at=datetime.now().isoformat()
        )
        self.assertEqual(task.id, 1)
        self.assertEqual(task.description, "Test task")
        self.assertEqual(task.priority, Priority.MEDIUM)
        self.assertFalse(task.completed)

    def test_task_post_init_converts_priority(self):
        """Test that __post_init__ converts string priority to enum."""
        task = Task(
            id=1,
            description="Test",
            priority="high",
            due_date=None,
            completed=False,
            created_at="2026-01-01T00:00:00"
        )
        self.assertEqual(task.priority, Priority.HIGH)
        self.assertIsInstance(task.priority, Priority)


class TestTodoList(unittest.TestCase):
    """Tests for the TodoList class."""

    def setUp(self):
        """Set up a temporary file for testing."""
        self.temp_file = tempfile.NamedTemporaryFile(delete=False)
        self.temp_file.close()
        self.todo_list = TodoList(data_file=self.temp_file.name)

    def tearDown(self):
        """Clean up the temporary file."""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)

    def test_init_creates_empty_list(self):
        """Test that a new TodoList is empty."""
        self.assertEqual(len(self.todo_list.tasks), 0)
        self.assertEqual(self.todo_list.next_id, 1)

    def test_add_task_basic(self):
        """Test adding a basic task."""
        task = self.todo_list.add_task("Buy groceries")
        self.assertEqual(task.id, 1)
        self.assertEqual(task.description, "Buy groceries")
        self.assertEqual(task.priority, Priority.MEDIUM)
        self.assertFalse(task.completed)
        self.assertIsNotNone(task.created_at)

    def test_add_task_with_priority(self):
        """Test adding a task with specific priority."""
        task = self.todo_list.add_task("Important task", priority=Priority.HIGH)
        self.assertEqual(task.priority, Priority.HIGH)

    def test_add_task_with_due_date(self):
        """Test adding a task with due date."""
        task = self.todo_list.add_task("Task with due date", due_date="2026-12-31")
        self.assertEqual(task.due_date, "2026-12-31")

    def test_add_task_empty_description_raises_error(self):
        """Test that adding a task with empty description raises ValueError."""
        with self.assertRaises(ValueError):
            self.todo_list.add_task("")

        with self.assertRaises(ValueError):
            self.todo_list.add_task("   ")

    def test_add_task_invalid_date_raises_error(self):
        """Test that invalid date format raises ValueError."""
        with self.assertRaises(ValueError):
            self.todo_list.add_task("Test", due_date="2026/12/31")

        with self.assertRaises(ValueError):
            self.todo_list.add_task("Test", due_date="invalid")

    def test_add_task_increments_id(self):
        """Test that task IDs increment correctly."""
        task1 = self.todo_list.add_task("Task 1")
        task2 = self.todo_list.add_task("Task 2")
        self.assertEqual(task1.id, 1)
        self.assertEqual(task2.id, 2)
        self.assertEqual(self.todo_list.next_id, 3)

    def test_get_task(self):
        """Test retrieving a task by ID."""
        added_task = self.todo_list.add_task("Test task")
        retrieved_task = self.todo_list.get_task(1)
        self.assertIsNotNone(retrieved_task)
        self.assertEqual(retrieved_task.id, added_task.id)
        self.assertEqual(retrieved_task.description, added_task.description)

    def test_get_task_nonexistent_returns_none(self):
        """Test that get_task returns None for nonexistent IDs."""
        self.assertIsNone(self.todo_list.get_task(999))

    def test_list_tasks_basic(self):
        """Test listing all tasks."""
        self.todo_list.add_task("Task 1")
        self.todo_list.add_task("Task 2")
        tasks = self.todo_list.list_tasks()
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0].id, 1)
        self.assertEqual(tasks[1].id, 2)

    def test_list_tasks_hide_completed(self):
        """Test listing tasks with completed hidden."""
        task1 = self.todo_list.add_task("Task 1")
        task2 = self.todo_list.add_task("Task 2")
        self.todo_list.complete_task(task1.id)

        tasks = self.todo_list.list_tasks(show_completed=False)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].id, 2)

    def test_list_tasks_filter_by_priority(self):
        """Test listing tasks filtered by priority."""
        self.todo_list.add_task("Low task", priority=Priority.LOW)
        self.todo_list.add_task("High task", priority=Priority.HIGH)
        self.todo_list.add_task("Another high", priority=Priority.HIGH)

        tasks = self.todo_list.list_tasks(priority_filter=Priority.HIGH)
        self.assertEqual(len(tasks), 2)
        for task in tasks:
            self.assertEqual(task.priority, Priority.HIGH)

    def test_list_tasks_sort_by_id(self):
        """Test listing tasks sorted by ID."""
        self.todo_list.add_task("Task 3")
        self.todo_list.add_task("Task 1")
        self.todo_list.add_task("Task 2")

        tasks = self.todo_list.list_tasks(sort_by="id")
        self.assertEqual([t.id for t in tasks], [1, 2, 3])

    def test_list_tasks_sort_by_priority(self):
        """Test listing tasks sorted by priority."""
        self.todo_list.add_task("Low", priority=Priority.LOW)
        self.todo_list.add_task("High", priority=Priority.HIGH)
        self.todo_list.add_task("Medium", priority=Priority.MEDIUM)

        tasks = self.todo_list.list_tasks(sort_by="priority")
        priorities = [t.priority for t in tasks]
        self.assertEqual(priorities, [Priority.HIGH, Priority.MEDIUM, Priority.LOW])

    def test_list_tasks_sort_by_due_date(self):
        """Test listing tasks sorted by due date."""
        self.todo_list.add_task("Task C", due_date="2026-03-03")
        self.todo_list.add_task("Task A", due_date="2026-03-01")
        self.todo_list.add_task("Task B", due_date="2026-03-02")

        tasks = self.todo_list.list_tasks(sort_by="due_date")
        due_dates = [t.due_date for t in tasks]
        self.assertEqual(due_dates, ["2026-03-01", "2026-03-02", "2026-03-03"])

    def test_complete_task(self):
        """Test marking a task as completed."""
        task = self.todo_list.add_task("Test task")
        self.assertFalse(task.completed)

        completed_task = self.todo_list.complete_task(task.id)
        self.assertTrue(completed_task.completed)
        self.assertIsNotNone(completed_task.completed_at)

        # Verify it's updated in the list
        retrieved = self.todo_list.get_task(task.id)
        self.assertTrue(retrieved.completed)

    def test_complete_task_nonexistent_raises_error(self):
        """Test that completing a nonexistent task raises KeyError."""
        with self.assertRaises(KeyError):
            self.todo_list.complete_task(999)

    def test_delete_task(self):
        """Test deleting a task."""
        task = self.todo_list.add_task("Test task")
        self.assertIsNotNone(self.todo_list.get_task(task.id))

        self.todo_list.delete_task(task.id)
        self.assertIsNone(self.todo_list.get_task(task.id))

    def test_delete_task_nonexistent_raises_error(self):
        """Test that deleting a nonexistent task raises KeyError."""
        with self.assertRaises(KeyError):
            self.todo_list.delete_task(999)

    def test_clear_completed(self):
        """Test clearing all completed tasks."""
        task1 = self.todo_list.add_task("Task 1")
        task2 = self.todo_list.add_task("Task 2")
        task3 = self.todo_list.add_task("Task 3")

        self.todo_list.complete_task(task1.id)
        self.todo_list.complete_task(task3.id)

        count = self.todo_list.clear_completed()
        self.assertEqual(count, 2)

        remaining = self.todo_list.list_tasks()
        self.assertEqual(len(remaining), 1)
        self.assertEqual(remaining[0].id, 2)

    def test_clear_completed_none_completed(self):
        """Test clearing completed when none are completed."""
        self.todo_list.add_task("Task 1")
        self.todo_list.add_task("Task 2")

        count = self.todo_list.clear_completed()
        self.assertEqual(count, 0)
        self.assertEqual(len(self.todo_list.list_tasks()), 2)

    def test_persistence(self):
        """Test that tasks are persisted to file."""
        # Add some tasks
        self.todo_list.add_task("Task 1", priority=Priority.HIGH)
        self.todo_list.add_task("Task 2", due_date="2026-12-31")

        # Create a new TodoList with the same file
        new_todo_list = TodoList(data_file=self.temp_file.name)

        # Verify tasks are loaded
        tasks = new_todo_list.list_tasks()
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0].description, "Task 1")
        self.assertEqual(tasks[0].priority, Priority.HIGH)
        self.assertEqual(tasks[1].description, "Task 2")
        self.assertEqual(tasks[1].due_date, "2026-12-31")
        self.assertEqual(new_todo_list.next_id, 3)


class TestTodoListWithCorruptedFile(unittest.TestCase):
    """Tests for TodoList with corrupted or invalid data files."""

    def test_load_corrupted_json(self):
        """Test that corrupted JSON file is handled gracefully."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("This is not JSON")
            temp_name = f.name

        try:
            # Should not raise an exception, just warn and start empty
            todo_list = TodoList(data_file=temp_name)
            self.assertEqual(len(todo_list.tasks), 0)
        finally:
            os.unlink(temp_name)

    def test_load_missing_file_creates_empty(self):
        """Test that non-existent file results in empty list."""
        non_existent = os.path.join(tempfile.gettempdir(), "non_existent_file.json")
        if os.path.exists(non_existent):
            os.unlink(non_existent)

        todo_list = TodoList(data_file=non_existent)
        self.assertEqual(len(todo_list.tasks), 0)
        self.assertEqual(todo_list.next_id, 1)


if __name__ == '__main__':
    unittest.main()
