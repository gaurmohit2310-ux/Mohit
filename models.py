#!/usr/bin/env python3
"""
Data Models for To-Do List Application
"""

from datetime import datetime, timedelta
from uuid import uuid4
import json

class Task:
    """Represents a to-do list task"""
    
    def __init__(self, title, category=None, priority='Medium', 
                 due_date=None, description=None, task_id=None):
        self.id = task_id or str(uuid4())
        self.title = title
        self.description = description or ''
        self.category = category or 'Other'
        self.priority = priority
        self.due_date = due_date  # ISO format: YYYY-MM-DD
        self.completed = False
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()
        self.completed_at = None
    
    def to_dict(self):
        """Convert task to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'priority': self.priority,
            'due_date': self.due_date,
            'completed': self.completed,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'completed_at': self.completed_at
        }
    
    @staticmethod
    def from_dict(data):
        """Create task from dictionary"""
        task = Task(
            title=data['title'],
            category=data.get('category', 'Other'),
            priority=data.get('priority', 'Medium'),
            due_date=data.get('due_date'),
            description=data.get('description'),
            task_id=data.get('id')
        )
        task.completed = data.get('completed', False)
        task.created_at = data.get('created_at', task.created_at)
        task.updated_at = data.get('updated_at', task.updated_at)
        task.completed_at = data.get('completed_at')
        return task
    
    def mark_complete(self):
        """Mark task as complete"""
        self.completed = True
        self.completed_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()
    
    def mark_incomplete(self):
        """Mark task as incomplete"""
        self.completed = False
        self.completed_at = None
        self.updated_at = datetime.now().isoformat()
    
    def is_overdue(self):
        """Check if task is overdue"""
        if not self.due_date or self.completed:
            return False
        return datetime.fromisoformat(self.due_date).date() < datetime.now().date()
    
    def is_due_today(self):
        """Check if task is due today"""
        if not self.due_date or self.completed:
            return False
        return datetime.fromisoformat(self.due_date).date() == datetime.now().date()
    
    def __repr__(self):
        return f"<Task {self.id}: {self.title}>"


class TaskList:
    """Container for managing multiple tasks"""
    
    def __init__(self):
        self.tasks = {}  # Dictionary to store tasks by ID
    
    def add_task(self, task):
        """Add a task to the list"""
        self.tasks[task.id] = task
        return task
    
    def get_task(self, task_id):
        """Get a task by ID"""
        return self.tasks.get(task_id)
    
    def update_task(self, task_id, **kwargs):
        """Update task properties"""
        task = self.get_task(task_id)
        if not task:
            return None
        
        for key, value in kwargs.items():
            if hasattr(task, key) and key != 'id':
                setattr(task, key, value)
        
        task.updated_at = datetime.now().isoformat()
        return task
    
    def delete_task(self, task_id):
        """Delete a task"""
        if task_id in self.tasks:
            del self.tasks[task_id]
            return True
        return False
    
    def get_all_tasks(self):
        """Get all tasks"""
        return list(self.tasks.values())
    
    def get_tasks_by_category(self, category):
        """Get tasks filtered by category"""
        return [t for t in self.tasks.values() if t.category == category]
    
    def get_tasks_by_priority(self, priority):
        """Get tasks filtered by priority"""
        return [t for t in self.tasks.values() if t.priority == priority]
    
    def get_completed_tasks(self):
        """Get all completed tasks"""
        return [t for t in self.tasks.values() if t.completed]
    
    def get_pending_tasks(self):
        """Get all pending (incomplete) tasks"""
        return [t for t in self.tasks.values() if not t.completed]
    
    def get_overdue_tasks(self):
        """Get all overdue tasks"""
        return [t for t in self.tasks.values() if t.is_overdue()]
    
    def get_today_tasks(self):
        """Get tasks due today"""
        return [t for t in self.tasks.values() if t.is_due_today()]
    
    def search_tasks(self, query):
        """Search tasks by title or description"""
        query = query.lower()
        return [
            t for t in self.tasks.values()
            if query in t.title.lower() or query in t.description.lower()
        ]
    
    def get_statistics(self):
        """Get task statistics"""
        total = len(self.tasks)
        completed = len(self.get_completed_tasks())
        pending = len(self.get_pending_tasks())
        overdue = len(self.get_overdue_tasks())
        
        return {
            'total_tasks': total,
            'completed_tasks': completed,
            'pending_tasks': pending,
            'overdue_tasks': overdue,
            'completion_rate': (completed / total * 100) if total > 0 else 0
        }
    
    def to_dict(self):
        """Convert all tasks to dictionaries"""
        return [task.to_dict() for task in self.tasks.values()]
    
    def from_dict(self, data):
        """Load tasks from list of dictionaries"""
        self.tasks = {}
        for task_data in data:
            task = Task.from_dict(task_data)
            self.tasks[task.id] = task
