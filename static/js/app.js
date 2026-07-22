// To-Do List Application - Frontend JavaScript

const API_URL = '/api';

// DOM Elements
const tasksContainer = document.getElementById('tasks-container') || document.querySelector('.tasks-list');
const newTaskBtn = document.getElementById('new-task-btn');
const taskModal = document.getElementById('task-modal');
const taskForm = document.getElementById('task-form');
const searchBox = document.getElementById('search-box');
const filterCategory = document.getElementById('filter-category');
const filterPriority = document.getElementById('filter-priority');
const filterStatus = document.getElementById('filter-status');

// Event listeners
if (newTaskBtn) {
    newTaskBtn.addEventListener('click', openNewTaskModal);
}

if (taskForm) {
    taskForm.addEventListener('submit', handleFormSubmit);
}

if (searchBox) {
    searchBox.addEventListener('input', debounce(handleSearch, 300));
}

// Functions

async function loadTasks(filters = {}) {
    try {
        let url = `${API_URL}/tasks`;
        const params = new URLSearchParams();

        if (filters.category) params.append('category', filters.category);
        if (filters.priority) params.append('priority', filters.priority);
        if (filters.completed !== undefined) params.append('completed', filters.completed);
        if (filters.search) params.append('search', filters.search);

        if (params.toString()) {
            url += '?' + params.toString();
        }

        const response = await fetch(url);
        const data = await response.json();

        if (data.success) {
            displayTasks(data.tasks);
        } else {
            console.error('Error loading tasks:', data.error);
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

function displayTasks(tasks) {
    if (!tasksContainer) return;

    if (tasks.length === 0) {
        tasksContainer.innerHTML = '<p class="empty-state">No tasks found. Create one to get started!</p>';
        return;
    }

    tasksContainer.innerHTML = tasks.map(task => `
        <div class="task-item ${task.completed ? 'completed' : ''}">
            <input type="checkbox" class="task-checkbox" ${task.completed ? 'checked' : ''}
                   onchange="toggleTask('${task.id}', this.checked)">
            <div class="task-content">
                <div class="task-title">${escapeHtml(task.title)}</div>
                ${task.description ? `<div class="task-description">${escapeHtml(task.description)}</div>` : ''}
                <div class="task-meta">
                    ${task.due_date ? `<span class="due-date">📅 ${formatDate(task.due_date)}</span>` : ''}
                    <span class="badge badge-${task.priority.toLowerCase()}">${task.priority}</span>
                    <span class="badge badge-category">${task.category}</span>
                </div>
            </div>
            <div class="task-actions">
                <button class="btn-icon btn-edit" onclick="editTask('${task.id}')">✏️</button>
                <button class="btn-icon btn-delete" onclick="deleteTask('${task.id}')">🗑️</button>
            </div>
        </div>
    `).join('');
}

async function toggleTask(taskId, completed) {
    try {
        const response = await fetch(`${API_URL}/tasks/${taskId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ completed })
        });
        const data = await response.json();

        if (data.success) {
            loadTasks();
        }
    } catch (error) {
        console.error('Error toggling task:', error);
    }
}

async function deleteTask(taskId) {
    if (!confirm('Are you sure you want to delete this task?')) return;

    try {
        const response = await fetch(`${API_URL}/tasks/${taskId}`, {
            method: 'DELETE'
        });
        const data = await response.json();

        if (data.success) {
            loadTasks();
        }
    } catch (error) {
        console.error('Error deleting task:', error);
    }
}

function openNewTaskModal() {
    if (taskModal) {
        taskModal.classList.add('active');
        document.getElementById('task-id').value = '';
        taskForm.reset();
    }
}

function closeTaskModal() {
    if (taskModal) {
        taskModal.classList.remove('active');
    }
}

async function handleFormSubmit(e) {
    e.preventDefault();

    const taskId = document.getElementById('task-id').value;
    const data = {
        title: document.getElementById('title').value,
        description: document.getElementById('description').value,
        category: document.getElementById('category').value,
        priority: document.getElementById('priority').value,
        due_date: document.getElementById('due_date').value
    };

    try {
        const url = taskId ? `${API_URL}/tasks/${taskId}` : `${API_URL}/tasks`;
        const method = taskId ? 'PUT' : 'POST';

        const response = await fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();

        if (result.success) {
            closeTaskModal();
            loadTasks();
        }
    } catch (error) {
        console.error('Error saving task:', error);
    }
}

async function editTask(taskId) {
    try {
        const response = await fetch(`${API_URL}/tasks/${taskId}`);
        const data = await response.json();

        if (data.success) {
            const task = data.task;
            document.getElementById('task-id').value = task.id;
            document.getElementById('title').value = task.title;
            document.getElementById('description').value = task.description;
            document.getElementById('category').value = task.category;
            document.getElementById('priority').value = task.priority;
            document.getElementById('due_date').value = task.due_date || '';
            openNewTaskModal();
        }
    } catch (error) {
        console.error('Error loading task:', error);
    }
}

function handleSearch(e) {
    const query = e.target.value;
    loadTasks({ search: query });
}

function handleFilter() {
    const filters = {
        category: filterCategory?.value || '',
        priority: filterPriority?.value || '',
        completed: filterStatus?.value === 'completed' ? true : filterStatus?.value === 'pending' ? false : undefined
    };
    loadTasks(filters);
}

// Utility functions

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Initialize
loadTasks();
