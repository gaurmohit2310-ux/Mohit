# To-Do List Application

A feature-rich to-do list application with local storage functionality. Organize your tasks, set priorities, deadlines, and categories.

## Features

✅ **Create, Read, Update, Delete Tasks** - Full CRUD operations  
✅ **Local Storage** - All data saved locally (JSON/SQLite)  
✅ **Task Categories** - Organize tasks by category  
✅ **Priority Levels** - Set task priorities (Low, Medium, High)  
✅ **Due Dates** - Add deadlines to tasks  
✅ **Task Completion** - Mark tasks as complete  
✅ **Search & Filter** - Find tasks by name, category, or priority  
✅ **Statistics** - View task completion statistics  
✅ **Data Persistence** - Automatic backup and recovery  
✅ **Web UI** - Beautiful Flask-based web interface  
✅ **REST API** - Full REST API for programmatic access  

## Project Structure

```
.
├── app.py                 # Main Flask application
├── models.py              # Data models
├── storage.py             # Local storage handler
├── api.py                 # REST API endpoints
├── requirements.txt       # Python dependencies
├── config.py              # Configuration settings
├── templates/             # HTML templates
│   ├── index.html        # Main dashboard
│   ├── task.html         # Task details
│   └── base.html         # Base template
├── static/                # Static files
│   ├── css/
│   │   └── style.css     # Stylesheet
│   └── js/
│       └── app.js        # Frontend JavaScript
└── data/                  # Local storage directory
    └── tasks.json        # Tasks database
```

## Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   python app.py
   ```

3. **Access the application:**
   - Web UI: http://localhost:5000
   - API: http://localhost:5000/api

## Usage

### Web Interface

- **Add Task**: Click "New Task" button and fill in details
- **Complete Task**: Check the checkbox next to a task
- **Edit Task**: Click the edit icon on a task
- **Delete Task**: Click the delete icon on a task
- **Filter Tasks**: Use category and priority filters
- **Search**: Search for tasks by name

### REST API

**Get all tasks:**
```bash
curl http://localhost:5000/api/tasks
```

**Create a task:**
```bash
curl -X POST http://localhost:5000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy groceries", "priority": "high", "category": "shopping"}'
```

**Update a task:**
```bash
curl -X PUT http://localhost:5000/api/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'
```

**Delete a task:**
```bash
curl -X DELETE http://localhost:5000/api/tasks/1
```

## Configuration

Edit `config.py` to customize:
- Storage format (JSON or SQLite)
- Default data directory
- Application settings

## Local Storage

Tasks are stored locally in one of two formats:

1. **JSON Format** (Default)
   - Human-readable
   - Easy to backup
   - File: `data/tasks.json`

2. **SQLite Format** (Optional)
   - More efficient for large datasets
   - Database file: `data/tasks.db`

## License

MIT
