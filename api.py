#!/usr/bin/env python3
"""
REST API endpoints for To-Do List Application
"""

from flask import Blueprint, request, jsonify
from datetime import datetime
from models import Task
import logging

logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__, url_prefix='/api')

# Global storage handler (will be set by app.py)
storage_handler = None

def set_storage(handler):
    """Set the storage handler for API"""
    global storage_handler
    storage_handler = handler

# Tasks endpoints

@api_bp.route('/tasks', methods=['GET'])
def get_tasks():
    """Get all tasks with optional filtering"""
    try:
        tasks = storage_handler.task_list.get_all_tasks()
        
        # Filter by category
        category = request.args.get('category')
        if category:
            tasks = [t for t in tasks if t.category == category]
        
        # Filter by priority
        priority = request.args.get('priority')
        if priority:
            tasks = [t for t in tasks if t.priority == priority]
        
        # Filter by completion status
        completed = request.args.get('completed')
        if completed is not None:
            completed_bool = completed.lower() == 'true'
            tasks = [t for t in tasks if t.completed == completed_bool]
        
        # Search query
        search = request.args.get('search')
        if search:
            tasks = storage_handler.task_list.search_tasks(search)
        
        return jsonify({
            'success': True,
            'count': len(tasks),
            'tasks': [t.to_dict() for t in tasks]
        })
    
    except Exception as e:
        logger.error(f"Error getting tasks: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/tasks/<task_id>', methods=['GET'])
def get_task(task_id):
    """Get a specific task"""
    try:
        task = storage_handler.task_list.get_task(task_id)
        if not task:
            return jsonify({'success': False, 'error': 'Task not found'}), 404
        
        return jsonify({'success': True, 'task': task.to_dict()})
    
    except Exception as e:
        logger.error(f"Error getting task: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/tasks', methods=['POST'])
def create_task():
    """Create a new task"""
    try:
        data = request.get_json()
        
        if not data or 'title' not in data:
            return jsonify({'success': False, 'error': 'Title is required'}), 400
        
        task = Task(
            title=data['title'],
            description=data.get('description'),
            category=data.get('category', 'Other'),
            priority=data.get('priority', 'Medium'),
            due_date=data.get('due_date')
        )
        
        storage_handler.task_list.add_task(task)
        storage_handler.save()
        
        logger.info(f"Created task: {task.id}")
        return jsonify({
            'success': True,
            'message': 'Task created successfully',
            'task': task.to_dict()
        }), 201
    
    except Exception as e:
        logger.error(f"Error creating task: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/tasks/<task_id>', methods=['PUT'])
def update_task(task_id):
    """Update a task"""
    try:
        task = storage_handler.task_list.get_task(task_id)
        if not task:
            return jsonify({'success': False, 'error': 'Task not found'}), 404
        
        data = request.get_json()
        
        # Handle completion toggle
        if 'completed' in data:
            if data['completed']:
                task.mark_complete()
            else:
                task.mark_incomplete()
        
        # Update other fields
        for field in ['title', 'description', 'category', 'priority', 'due_date']:
            if field in data:
                setattr(task, field, data[field])
        
        task.updated_at = datetime.now().isoformat()
        storage_handler.save()
        
        logger.info(f"Updated task: {task_id}")
        return jsonify({
            'success': True,
            'message': 'Task updated successfully',
            'task': task.to_dict()
        })
    
    except Exception as e:
        logger.error(f"Error updating task: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a task"""
    try:
        if not storage_handler.task_list.get_task(task_id):
            return jsonify({'success': False, 'error': 'Task not found'}), 404
        
        storage_handler.task_list.delete_task(task_id)
        storage_handler.save()
        
        logger.info(f"Deleted task: {task_id}")
        return jsonify({'success': True, 'message': 'Task deleted successfully'})
    
    except Exception as e:
        logger.error(f"Error deleting task: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


# Statistics endpoints

@api_bp.route('/statistics', methods=['GET'])
def get_statistics():
    """Get task statistics"""
    try:
        stats = storage_handler.task_list.get_statistics()
        return jsonify({'success': True, 'statistics': stats})
    
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/tasks/overdue', methods=['GET'])
def get_overdue_tasks():
    """Get all overdue tasks"""
    try:
        tasks = storage_handler.task_list.get_overdue_tasks()
        return jsonify({
            'success': True,
            'count': len(tasks),
            'tasks': [t.to_dict() for t in tasks]
        })
    
    except Exception as e:
        logger.error(f"Error getting overdue tasks: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/tasks/today', methods=['GET'])
def get_today_tasks():
    """Get tasks due today"""
    try:
        tasks = storage_handler.task_list.get_today_tasks()
        return jsonify({
            'success': True,
            'count': len(tasks),
            'tasks': [t.to_dict() for t in tasks]
        })
    
    except Exception as e:
        logger.error(f"Error getting today's tasks: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


# Backup endpoints

@api_bp.route('/backups', methods=['GET'])
def get_backups():
    """List available backups"""
    try:
        backups = storage_handler.get_backups()
        return jsonify({
            'success': True,
            'count': len(backups),
            'backups': backups
        })
    
    except Exception as e:
        logger.error(f"Error getting backups: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/backups/<backup_name>/restore', methods=['POST'])
def restore_backup(backup_name):
    """Restore from a backup"""
    try:
        backup_path = storage_handler.backup_dir / backup_name
        if not backup_path.exists():
            return jsonify({'success': False, 'error': 'Backup not found'}), 404
        
        storage_handler.restore_backup(backup_path)
        return jsonify({'success': True, 'message': 'Backup restored successfully'})
    
    except Exception as e:
        logger.error(f"Error restoring backup: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
