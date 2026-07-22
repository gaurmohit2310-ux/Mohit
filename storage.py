#!/usr/bin/env python3
"""
Local Storage Handler for To-Do List Application
Supports both JSON and SQLite storage formats
"""

import json
import logging
import shutil
from datetime import datetime
from pathlib import Path
from models import Task, TaskList
from config import (
    JSON_DB_PATH, SQLITE_DB_PATH, BACKUP_DIR,
    STORAGE_FORMAT, AUTO_BACKUP_ENABLED, BACKUP_RETENTION_DAYS
)

logger = logging.getLogger(__name__)

class StorageHandler:
    """Base class for storage handlers"""
    
    def __init__(self):
        self.task_list = TaskList()
    
    def save(self):
        raise NotImplementedError
    
    def load(self):
        raise NotImplementedError
    
    def backup(self):
        raise NotImplementedError


class JSONStorage(StorageHandler):
    """JSON-based local storage"""
    
    def __init__(self, db_path=JSON_DB_PATH):
        super().__init__()
        self.db_path = db_path
        self.load()
    
    def save(self):
        """Save tasks to JSON file"""
        try:
            if AUTO_BACKUP_ENABLED:
                self.backup()
            
            with open(self.db_path, 'w') as f:
                json.dump(self.task_list.to_dict(), f, indent=2)
            
            logger.info(f"Tasks saved to {self.db_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error saving tasks: {e}")
            return False
    
    def load(self):
        """Load tasks from JSON file"""
        try:
            if self.db_path.exists():
                with open(self.db_path, 'r') as f:
                    data = json.load(f)
                    self.task_list.from_dict(data)
                logger.info(f"Loaded {len(self.task_list.tasks)} tasks from {self.db_path}")
            else:
                logger.info(f"No existing tasks file at {self.db_path}")
        
        except Exception as e:
            logger.error(f"Error loading tasks: {e}")
            self.task_list = TaskList()
    
    def backup(self):
        """Create backup of tasks file"""
        try:
            if not self.db_path.exists():
                return
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = BACKUP_DIR / f"tasks_backup_{timestamp}.json"
            shutil.copy2(self.db_path, backup_path)
            logger.info(f"Backup created at {backup_path}")
            
            # Clean old backups
            self._cleanup_old_backups()
        
        except Exception as e:
            logger.error(f"Error creating backup: {e}")
    
    def _cleanup_old_backups(self):
        """Remove old backup files"""
        try:
            cutoff_date = datetime.now().timestamp() - (BACKUP_RETENTION_DAYS * 86400)
            
            for backup_file in BACKUP_DIR.glob('tasks_backup_*.json'):
                if backup_file.stat().st_mtime < cutoff_date:
                    backup_file.unlink()
                    logger.info(f"Deleted old backup: {backup_file}")
        
        except Exception as e:
            logger.error(f"Error cleaning up backups: {e}")
    
    def restore_backup(self, backup_path):
        """Restore tasks from backup file"""
        try:
            shutil.copy2(backup_path, self.db_path)
            self.load()
            logger.info(f"Restored from backup: {backup_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error restoring backup: {e}")
            return False
    
    def get_backups(self):
        """List available backup files"""
        backups = []
        for backup_file in BACKUP_DIR.glob('tasks_backup_*.json'):
            backups.append({
                'path': str(backup_file),
                'filename': backup_file.name,
                'size': backup_file.stat().st_size,
                'modified': datetime.fromtimestamp(backup_file.stat().st_mtime).isoformat()
            })
        return sorted(backups, key=lambda x: x['modified'], reverse=True)


class SQLiteStorage(StorageHandler):
    """SQLite-based local storage"""
    
    def __init__(self, db_path=SQLITE_DB_PATH):
        super().__init__()
        self.db_path = db_path
        self.connection = None
        self._init_db()
        self.load()
    
    def _init_db(self):
        """Initialize SQLite database"""
        try:
            import sqlite3
            self.connection = sqlite3.connect(str(self.db_path))
            self.cursor = self.connection.cursor()
            
            # Create tasks table if it doesn't exist
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT,
                    category TEXT,
                    priority TEXT,
                    due_date TEXT,
                    completed INTEGER,
                    created_at TEXT,
                    updated_at TEXT,
                    completed_at TEXT
                )
            ''')
            self.connection.commit()
            logger.info(f"SQLite database initialized at {self.db_path}")
        
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
    
    def save(self):
        """Save tasks to SQLite database"""
        try:
            if AUTO_BACKUP_ENABLED:
                self.backup()
            
            # Clear existing tasks
            self.cursor.execute('DELETE FROM tasks')
            
            # Insert all tasks
            for task in self.task_list.get_all_tasks():
                self.cursor.execute('''
                    INSERT INTO tasks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    task.id, task.title, task.description, task.category,
                    task.priority, task.due_date, int(task.completed),
                    task.created_at, task.updated_at, task.completed_at
                ))
            
            self.connection.commit()
            logger.info(f"Saved {len(self.task_list.tasks)} tasks to SQLite")
            return True
        
        except Exception as e:
            logger.error(f"Error saving tasks: {e}")
            return False
    
    def load(self):
        """Load tasks from SQLite database"""
        try:
            self.cursor.execute('SELECT * FROM tasks')
            rows = self.cursor.fetchall()
            
            for row in rows:
                task = Task(
                    title=row[1],
                    category=row[3],
                    priority=row[4],
                    due_date=row[5],
                    description=row[2],
                    task_id=row[0]
                )
                task.completed = bool(row[6])
                task.created_at = row[7]
                task.updated_at = row[8]
                task.completed_at = row[9]
                self.task_list.add_task(task)
            
            logger.info(f"Loaded {len(self.task_list.tasks)} tasks from SQLite")
        
        except Exception as e:
            logger.error(f"Error loading tasks: {e}")
    
    def backup(self):
        """Create backup of database file"""
        try:
            if not self.db_path.exists():
                return
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = BACKUP_DIR / f"tasks_backup_{timestamp}.db"
            shutil.copy2(self.db_path, backup_path)
            logger.info(f"Backup created at {backup_path}")
        
        except Exception as e:
            logger.error(f"Error creating backup: {e}")
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()


def get_storage_handler():
    """Factory function to get appropriate storage handler"""
    if STORAGE_FORMAT == 'sqlite':
        return SQLiteStorage()
    else:
        return JSONStorage()
