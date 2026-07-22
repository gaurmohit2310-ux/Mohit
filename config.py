#!/usr/bin/env python3
"""
Configuration settings for Random Joke Generator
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

# File paths
JOKES_CACHE_PATH = DATA_DIR / 'jokes.json'
FAVORITES_PATH = DATA_DIR / 'favorites.json'

# API settings
API_TIMEOUT = 10  # seconds
MAX_RETRIES = 3

# Supported joke categories
JOKE_CATEGORIES = [
    'Programming',
    'General',
    'Knock-Knock',
    'Dark',
    'Pun',
    'Spooky',
    'Christmas'
]

DEFAULT_CATEGORY = 'General'

# Rate limiting
RATE_LIMIT_ENABLED = True
RATE_LIMIT_REQUESTS = 100  # requests
RATE_LIMIT_WINDOW = 3600   # seconds (1 hour)

# Cache settings
CACHE_ENABLED = True
CACHE_EXPIRY = 24 * 3600   # 24 hours in seconds

# Favorite jokes settings
MAX_FAVORITES = 100

# External API URLs
API_ENDPOINTS = {
    'jokapi': 'https://v2.jokeapi.dev/joke/Any',
    'official_joke': 'https://official-joke-api.appspot.com/random_joke',
    'ninja_jokes': 'https://api.api-ninjas.com/v1/jokes',
    'dad_jokes': 'https://icanhazdadjoke.com/'
}
