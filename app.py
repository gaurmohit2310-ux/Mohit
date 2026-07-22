#!/usr/bin/env python3
"""
Main Flask Application for To-Do List
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import logging
from pathlib import Path

from config import DEBUG, PORT, HOST, DEFAULT_CATEGORIES, PRIORITY_LEVELS
from storage import get_storage_handler
from api import api_bp, set_storage

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize storage
storage_handler = get_storage_handler()
set_storage(storage_handler)

# Register API blueprint
app.register_blueprint(api_bp)

# Web routes

@app.route('/')
def index():
    """Main dashboard page"""
    try:
        stats = storage_handler.task_list.get_statistics()
        tasks = storage_handler.task_list.get_all_tasks()
        
        # Sort tasks by priority and due date
        priority_order = {'High': 0, 'Medium': 1, 'Low': 2}
        tasks.sort(key=lambda t: (priority_order.get(t.priority, 3), t.due_date or ''))
        
        return render_template('index.html',
                             tasks=tasks,
                             statistics=stats,
                             categories=DEFAULT_CATEGORIES,
                             priorities=PRIORITY_LEVELS)
    
    except Exception as e:
        logger.error(f"Error loading dashboard: {e}")
        return f"Error loading dashboard: {e}", 500


@app.route('/task/<task_id>')
def view_task(task_id):
    """View task details page"""
    try:
        task = storage_handler.task_list.get_task(task_id)
        if not task:
            return "Task not found", 404
        
        return render_template('task.html',
                             task=task,
                             categories=DEFAULT_CATEGORIES,
                             priorities=PRIORITY_LEVELS)
    
    except Exception as e:
        logger.error(f"Error loading task: {e}")
        return f"Error loading task: {e}", 500


# Error handlers

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'success': False, 'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({'success': False, 'error': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info(f"Starting To-Do List Application on {HOST}:{PORT}")
    app.run(debug=DEBUG, host=HOST, port=PORT)
