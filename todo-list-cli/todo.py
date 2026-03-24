#!/usr/bin/env python3
"""
Todo List CLI - A simple command-line to-do list application.

This CLI tool allows users to manage their tasks with basic CRUD operations.
Tasks are stored in a JSON file for persistence.

Features:
- Add, list, mark complete, delete tasks
- Task priority levels (low, medium, high)
- Task due dates
- Filter and sort tasks

Usage:
    python todo.py add "Buy groceries" --priority high --due 2026-03-25
    python todo.py list
    python todo.py complete 1
    python todo.py delete 1
"""

import argparse
import json
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum


class Priority(Enum):
    """Task priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class Task:
    """Represents a single task in the todo list."""
    id: int
    description: str
    priority: Priority
    due_date: Optional[str]
    completed: bool
    created_at: str
    completed_at: Optional[str] = None

    def __post_init__(self):
        """Convert string priority to enum if necessary."""
        if isinstance(self.priority, str):
            self.priority = Priority(self.priority)


class TodoList:
    """Manages a collection of tasks with persistence."""

    DEFAULT_DATA_FILE = os.path.expanduser("~/.todo_list.json")

    def __init__(self, data_file: Optional[str] = None):
        """
        Initialize the todo list.

        Args:
            data_file: Path to the JSON file for storing tasks.
                       If None, uses the default location.
        """
        self.data_file = data_file or self.DEFAULT_DATA_FILE
        self.tasks: Dict[int, Task] = {}
        self.next_id = 1
        self._load_tasks()

    def _load_tasks(self) -> None:
        """Load tasks from the JSON file if it exists."""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.next_id = data.get('next_id', 1)
                    for task_data in data.get('tasks', []):
                        task = Task(**task_data)
                        self.tasks[task.id] = task
        except json.JSONDecodeError as e:
            print(f"Warning: Could not load tasks from {self.data_file}: {e}", file=sys.stderr)
            print("Starting with an empty task list.", file=sys.stderr)
        except (IOError, PermissionError) as e:
            print(f"Warning: Could not read tasks file: {e}", file=sys.stderr)
            print("Starting with an empty task list.", file=sys.stderr)

    def _save_tasks(self) -> None:
        """Save tasks to the JSON file."""
        try:
            # Convert Task objects to serializable dictionaries
            # Handle Priority enum conversion
            tasks_data = []
            for task in self.tasks.values():
                task_dict = {
                    'id': task.id,
                    'description': task.description,
                    'priority': task.priority.value,  # Convert to enum value
                    'due_date': task.due_date,
                    'completed': task.completed,
                    'created_at': task.created_at,
                    'completed_at': task.completed_at
                }
                tasks_data.append(task_dict)

            data = {
                'next_id': self.next_id,
                'tasks': tasks_data
            }

            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except (IOError, PermissionError) as e:
            raise RuntimeError(f"Could not save tasks: {e}") from e

    def add_task(
        self,
        description: str,
        priority: Priority = Priority.MEDIUM,
        due_date: Optional[str] = None
    ) -> Task:
        """
        Add a new task to the todo list.

        Args:
            description: The task description.
            priority: The priority level.
            due_date: Optional due date in YYYY-MM-DD format.

        Returns:
            The newly created Task object.

        Raises:
            ValueError: If description is empty or due_date is invalid.
        """
        if not description or not description.strip():
            raise ValueError("Task description cannot be empty")

        # Validate due date if provided
        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                raise ValueError(f"Invalid date format: {due_date}. Use YYYY-MM-DD")

        task = Task(
            id=self.next_id,
            description=description.strip(),
            priority=priority,
            due_date=due_date,
            completed=False,
            created_at=datetime.now().isoformat()
        )

        self.tasks[task.id] = task
        self.next_id += 1
        self._save_tasks()
        return task

    def get_task(self, task_id: int) -> Optional[Task]:
        """
        Get a task by ID.

        Args:
            task_id: The ID of the task to retrieve.

        Returns:
            The Task object if found, None otherwise.
        """
        return self.tasks.get(task_id)

    def list_tasks(
        self,
        show_completed: bool = True,
        priority_filter: Optional[Priority] = None,
        sort_by: str = "id"
    ) -> List[Task]:
        """
        List tasks with optional filtering and sorting.

        Args:
            show_completed: Whether to include completed tasks.
            priority_filter: Filter by priority level.
            sort_by: Field to sort by (id, due_date, priority).

        Returns:
            List of Task objects matching the criteria.
        """
        tasks = list(self.tasks.values())

        # Filter
        if not show_completed:
            tasks = [t for t in tasks if not t.completed]

        if priority_filter:
            tasks = [t for t in tasks if t.priority == priority_filter]

        # Sort
        def sort_key(task: Task) -> tuple:
            if sort_by == "due_date":
                return (task.due_date or "9999-12-31", task.id)
            elif sort_by == "priority":
                priority_order = {Priority.HIGH: 0, Priority.MEDIUM: 1, Priority.LOW: 2}
                return (priority_order[task.priority], task.id)
            else:
                return (task.id,)

        tasks.sort(key=sort_key)
        return tasks

    def complete_task(self, task_id: int) -> Task:
        """
        Mark a task as completed.

        Args:
            task_id: The ID of the task to complete.

        Returns:
            The updated Task object.

        Raises:
            KeyError: If the task does not exist.
        """
        task = self.get_task(task_id)
        if not task:
            raise KeyError(f"Task with ID {task_id} not found")

        task.completed = True
        task.completed_at = datetime.now().isoformat()
        self._save_tasks()
        return task

    def delete_task(self, task_id: int) -> None:
        """
        Delete a task.

        Args:
            task_id: The ID of the task to delete.

        Raises:
            KeyError: If the task does not exist.
        """
        if task_id not in self.tasks:
            raise KeyError(f"Task with ID {task_id} not found")

        del self.tasks[task_id]
        self._save_tasks()

    def clear_completed(self) -> int:
        """
        Clear all completed tasks.

        Returns:
            Number of tasks removed.
        """
        completed_ids = [id for id, task in self.tasks.items() if task.completed]
        for task_id in completed_ids:
            del self.tasks[task_id]

        if completed_ids:
            self._save_tasks()
        return len(completed_ids)


class TodoCLI:
    """Command-line interface for the TodoList application."""

    def __init__(self, todo_list: TodoList):
        """
        Initialize the CLI.

        Args:
            todo_list: The TodoList instance to use.
        """
        self.todo_list = todo_list
        self.parser = self._create_parser()

    def _create_parser(self) -> argparse.ArgumentParser:
        """Create the argument parser."""
        parser = argparse.ArgumentParser(
            description="Todo List CLI - Manage your tasks from the command line",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  %(prog)s add "Buy groceries" --priority high --due 2026-03-25
  %(prog)s list
  %(prog)s list --no-completed --sort due_date
  %(prog)s complete 1
  %(prog)s delete 1
  %(prog)s clear-completed
            """
        )

        subparsers = parser.add_subparsers(title="Commands", dest="command")

        # Add command
        add_parser = subparsers.add_parser("add", help="Add a new task")
        add_parser.add_argument("description", help="Task description")
        add_parser.add_argument(
            "--priority", "-p",
            choices=["low", "medium", "high"],
            default="medium",
            help="Task priority (default: medium)"
        )
        add_parser.add_argument(
            "--due", "-d",
            help="Due date in YYYY-MM-DD format"
        )

        # List command
        list_parser = subparsers.add_parser("list", help="List tasks")
        list_parser.add_argument(
            "--no-completed", "-n",
            action="store_true",
            help="Hide completed tasks"
        )
        list_parser.add_argument(
            "--priority", "-p",
            choices=["low", "medium", "high"],
            help="Filter by priority"
        )
        list_parser.add_argument(
            "--sort", "-s",
            choices=["id", "due_date", "priority"],
            default="id",
            help="Sort tasks by field (default: id)"
        )

        # Complete command
        complete_parser = subparsers.add_parser("complete", help="Mark a task as completed")
        complete_parser.add_argument("task_id", type=int, help="Task ID")

        # Delete command
        delete_parser = subparsers.add_parser("delete", help="Delete a task")
        delete_parser.add_argument("task_id", type=int, help="Task ID")

        # Clear completed command
        subparsers.add_parser("clear-completed", help="Clear all completed tasks")

        # Show command
        show_parser = subparsers.add_parser("show", help="Show details of a specific task")
        show_parser.add_argument("task_id", type=int, help="Task ID")

        return parser

    def _format_task(self, task: Task, show_details: bool = False) -> str:
        """
        Format a task for display.

        Args:
            task: The task to format.
            show_details: Whether to show detailed information.

        Returns:
            Formatted string representation of the task.
        """
        status = "✓" if task.completed else "○"
        priority_colors = {
            Priority.HIGH: "\033[91m",  # Red
            Priority.MEDIUM: "\033[93m",  # Yellow
            Priority.LOW: "\033[92m"  # Green
        }
        reset = "\033[0m"

        priority_str = f"{priority_colors[task.priority]}[{task.priority.value}]{reset}"

        if show_details:
            lines = [
                f"Task #{task.id}",
                f"  Description: {task.description}",
                f"  Status:      {'Completed' if task.completed else 'Pending'}",
                f"  Priority:    {task.priority.value}",
            ]
            if task.due_date:
                lines.append(f"  Due:         {task.due_date}")
            lines.append(f"  Created:     {task.created_at}")
            if task.completed_at:
                lines.append(f"  Completed:   {task.completed_at}")
            return "\n".join(lines)
        else:
            due_str = f" (due: {task.due_date})" if task.due_date else ""
            return f"{status} {task.id:3d} {priority_str} {task.description}{due_str}"

    def run(self, args: Optional[List[str]] = None) -> int:
        """
        Run the CLI with the given arguments.

        Args:
            args: Command-line arguments. If None, uses sys.argv[1:].

        Returns:
            Exit code (0 for success, 1 for error).
        """
        parsed_args = self.parser.parse_args(args)

        if not parsed_args.command:
            self.parser.print_help()
            return 1

        try:
            if parsed_args.command == "add":
                task = self.todo_list.add_task(
                    parsed_args.description,
                    Priority(parsed_args.priority),
                    parsed_args.due
                )
                print(f"Added task #{task.id}: {task.description}")
                return 0

            elif parsed_args.command == "list":
                priority_filter = Priority(parsed_args.priority) if parsed_args.priority else None
                tasks = self.todo_list.list_tasks(
                    show_completed=not parsed_args.no_completed,
                    priority_filter=priority_filter,
                    sort_by=parsed_args.sort
                )

                if not tasks:
                    print("No tasks found.")
                    return 0

                for task in tasks:
                    print(self._format_task(task))
                return 0

            elif parsed_args.command == "complete":
                task = self.todo_list.complete_task(parsed_args.task_id)
                print(f"Completed task #{task.id}: {task.description}")
                return 0

            elif parsed_args.command == "delete":
                self.todo_list.delete_task(parsed_args.task_id)
                print(f"Deleted task #{parsed_args.task_id}")
                return 0

            elif parsed_args.command == "clear-completed":
                count = self.todo_list.clear_completed()
                print(f"Cleared {count} completed task(s)")
                return 0

            elif parsed_args.command == "show":
                task = self.todo_list.get_task(parsed_args.task_id)
                if not task:
                    print(f"Task with ID {parsed_args.task_id} not found", file=sys.stderr)
                    return 1
                print(self._format_task(task, show_details=True))
                return 0

            else:
                print(f"Unknown command: {parsed_args.command}", file=sys.stderr)
                return 1

        except KeyboardInterrupt:
            print("\nOperation cancelled by user", file=sys.stderr)
            return 130
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1


def main() -> int:
    """
    Main entry point for the CLI application.

    Returns:
        Exit code.
    """
    todo_list = TodoList()
    cli = TodoCLI(todo_list)
    return cli.run()


if __name__ == "__main__":
    sys.exit(main())
