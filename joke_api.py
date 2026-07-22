#!/usr/bin/env python3
"""
External API Handler for Joke Generator
Integrates with multiple joke APIs
"""

import requests
import logging
import random
from typing import Dict, Optional, List
from config import API_ENDPOINTS, API_TIMEOUT, MAX_RETRIES

logger = logging.getLogger(__name__)

class JokeAPIHandler:
    """Base class for joke API handlers"""
    
    def __init__(self, timeout=API_TIMEOUT):
        self.timeout = timeout
        self.session = requests.Session()
    
    def fetch_joke(self, category=None) -> Optional[Dict]:
        """Fetch a joke from the API"""
        raise NotImplementedError
    
    def _make_request(self, url, params=None):
        """Make HTTP request with error handling"""
        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"API request failed: {e}")
            return None


class JokeAPIv2Handler(JokeAPIHandler):
    """Handler for JokeAPI v2"""
    
    def __init__(self):
        super().__init__()
        self.base_url = 'https://v2.jokeapi.dev/joke'
        self.categories = ['Programming', 'Miscellaneous', 'Dark', 'Pun', 'Spooky', 'Christmas']
    
    def fetch_joke(self, category=None) -> Optional[Dict]:
        """Fetch joke from JokeAPI v2"""
        try:
            cat = category if category in self.categories else 'Any'
            url = f"{self.base_url}/{cat}"
            
            params = {
                'format': 'json',
                'type': 'single'  # Get single-part jokes only
            }
            
            data = self._make_request(url, params)
            
            if data and not data.get('error'):
                return {
                    'source': 'JokeAPI',
                    'joke': data.get('joke'),
                    'category': data.get('category'),
                    'type': data.get('type')
                }
        
        except Exception as e:
            logger.error(f"Error fetching from JokeAPI: {e}")
        
        return None


class OfficialJokeAPIHandler(JokeAPIHandler):
    """Handler for Official Joke API"""
    
    def __init__(self):
        super().__init__()
        self.base_url = 'https://official-joke-api.appspot.com'
    
    def fetch_joke(self, category=None) -> Optional[Dict]:
        """Fetch joke from Official Joke API"""
        try:
            endpoint = f"{self.base_url}/random_joke"
            data = self._make_request(endpoint)
            
            if data:
                return {
                    'source': 'Official Joke API',
                    'joke': f"{data.get('setup')} {data.get('punchline')}",
                    'category': data.get('type'),
                    'type': 'single'
                }
        
        except Exception as e:
            logger.error(f"Error fetching from Official Joke API: {e}")
        
        return None


class NinjaJokesHandler(JokeAPIHandler):
    """Handler for API Ninjas Jokes API"""
    
    def __init__(self, api_key=None):
        super().__init__()
        self.base_url = 'https://api.api-ninjas.com/v1/jokes'
        self.api_key = api_key
    
    def fetch_joke(self, category=None) -> Optional[Dict]:
        """Fetch joke from API Ninjas"""
        try:
            headers = {}
            if self.api_key:
                headers['X-Api-Key'] = self.api_key
            
            response = self.session.get(
                self.base_url,
                headers=headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            
            if data and len(data) > 0:
                joke = data[0]
                return {
                    'source': 'API Ninjas',
                    'joke': joke.get('joke'),
                    'category': 'General',
                    'type': 'single'
                }
        
        except Exception as e:
            logger.error(f"Error fetching from API Ninjas: {e}")
        
        return None


class DadJokesHandler(JokeAPIHandler):
    """Handler for Dad Jokes API"""
    
    def __init__(self):
        super().__init__()
        self.base_url = 'https://icanhazdadjoke.com'
    
    def fetch_joke(self, category=None) -> Optional[Dict]:
        """Fetch joke from Dad Jokes API"""
        try:
            headers = {'Accept': 'application/json'}
            response = self.session.get(
                self.base_url,
                headers=headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            
            return {
                'source': 'Dad Jokes',
                'joke': data.get('joke'),
                'category': 'Dad Jokes',
                'type': 'single'
            }
        
        except Exception as e:
            logger.error(f"Error fetching from Dad Jokes: {e}")
        
        return None


class JokeGenerator:
    """Main joke generator using multiple APIs"""
    
    def __init__(self):
        self.handlers = [
            JokeAPIv2Handler(),
            OfficialJokeAPIHandler(),
            NinjaJokesHandler(),
            DadJokesHandler()
        ]
    
    def get_random_joke(self, category=None) -> Optional[Dict]:
        """Get a random joke from available APIs"""
        logger.info(f"Fetching joke for category: {category}")
        
        # Try each handler
        for attempt in range(MAX_RETRIES):
            handler = random.choice(self.handlers)
            joke = handler.fetch_joke(category)
            
            if joke:
                return joke
        
        # Fallback joke
        logger.warning("All APIs failed, returning fallback joke")
        return self._get_fallback_joke()
    
    def get_category_joke(self, category) -> Optional[Dict]:
        """Get joke for specific category"""
        logger.info(f"Fetching {category} joke")
        
        # Use JokeAPI for category-specific requests
        handler = JokeAPIv2Handler()
        joke = handler.fetch_joke(category)
        
        if not joke:
            # Fallback to random joke
            return self.get_random_joke()
        
        return joke
    
    def get_multiple_jokes(self, count=5) -> List[Dict]:
        """Fetch multiple jokes"""
        jokes = []
        for _ in range(count):
            joke = self.get_random_joke()
            if joke:
                jokes.append(joke)
        return jokes
    
    @staticmethod
    def _get_fallback_joke() -> Dict:
        """Return a fallback joke when APIs fail"""
        fallback_jokes = [
            {
                'source': 'Fallback',
                'joke': 'Why do programmers prefer dark mode? Because light attracts bugs!',
                'category': 'Programming',
                'type': 'single'
            },
            {
                'source': 'Fallback',
                'joke': "Why did the developer go broke? Because he used up all his cache!",
                'category': 'Programming',
                'type': 'single'
            },
            {
                'source': 'Fallback',
                'joke': 'How many programmers does it take to change a light bulb? None, that is a hardware problem!',
                'category': 'Programming',
                'type': 'single'
            },
            {
                'source': 'Fallback',
                'joke': 'Why do Java developers wear glasses? Because they don\'t C#!',
                'category': 'Programming',
                'type': 'single'
            }
        ]
        return random.choice(fallback_jokes)
