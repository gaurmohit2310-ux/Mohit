#!/usr/bin/env python3
"""
Configuration settings for To-Do List Application
"""

import os
from pathlib import Path

# Application settings
DEBUG = True
PORT = 5000
HOST = '0.0.0.0'

# Data storage settings
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
DATA_DIR.mkdir(exist_ok=True)

# Storage format: 'json' or 'sqlite'
STORAGE_FORMAT = 'json'

# File paths
JSON_DB_PATH = DATA_DIR / 'tasks.json'
SQLITE_DB_PATH = DATA_DIR / 'tasks.db'
BACKUP_DIR = DATA_DIR / 'backups'
BACKUP_DIR.mkdir(exist_ok=True)

# SQLAlchemy settings (if using SQLite)
SQLALCHEMY_DATABASE_URI = f'sqlite:///{SQLITE_DB_PATH}'
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Task categories
DEFAULT_CATEGORIES = [
    'Work',
    'Personal',
    'Shopping',
    'Health',
    'Finance',
    'Education',
    'Other'
]

# Priority levels
PRIORITY_LEVELS = ['Low', 'Medium', 'High']
DEFAULT_PRIORITY = 'Medium'

# Pagination
TASKS_PER_PAGE = 20

# Backup settings
AUTO_BACKUP_ENABLED = True
BACKUP_RETENTION_DAYS = 30
