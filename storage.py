#!/usr/bin/env python3
"""
Local Storage Manager for Joke Generator
Handles caching jokes and managing favorites
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from config import JOKES_CACHE_PATH, FAVORITES_PATH, MAX_FAVORITES, CACHE_EXPIRY

logger = logging.getLogger(__name__)

class JokeStorage:
    """Manages local storage of jokes"""
    
    def __init__(self):
        self.cache_path = JOKES_CACHE_PATH
        self.favorites_path = FAVORITES_PATH
        self._init_storage()
    
    def _init_storage(self):
        """Initialize storage files"""
        try:
            if not self.cache_path.exists():
                with open(self.cache_path, 'w') as f:
                    json.dump([], f)
            
            if not self.favorites_path.exists():
                with open(self.favorites_path, 'w') as f:
                    json.dump([], f)
            
            logger.info("Storage initialized")
        
        except Exception as e:
            logger.error(f"Error initializing storage: {e}")
    
    # Cache methods
    
    def add_to_cache(self, joke: Dict) -> bool:
        """Add joke to cache"""
        try:
            with open(self.cache_path, 'r') as f:
                cache = json.load(f)
            
            # Add metadata
            joke['cached_at'] = datetime.now().isoformat()
            cache.append(joke)
            
            # Keep only recent jokes (limit cache size)
            if len(cache) > 1000:
                cache = cache[-1000:]
            
            with open(self.cache_path, 'w') as f:
                json.dump(cache, f, indent=2)
            
            logger.info(f"Added joke to cache: {joke.get('source')}")
            return True
        
        except Exception as e:
            logger.error(f"Error adding to cache: {e}")
            return False
    
    def get_cache(self) -> List[Dict]:
        """Get all cached jokes"""
        try:
            with open(self.cache_path, 'r') as f:
                return json.load(f)
        
        except Exception as e:
            logger.error(f"Error reading cache: {e}")
            return []
    
    def search_cache(self, keyword: str) -> List[Dict]:
        """Search jokes in cache"""
        try:
            cache = self.get_cache()
            keyword = keyword.lower()
            
            results = [
                joke for joke in cache
                if keyword in joke.get('joke', '').lower()
            ]
            
            logger.info(f"Found {len(results)} jokes matching '{keyword}'")
            return results
        
        except Exception as e:
            logger.error(f"Error searching cache: {e}")
            return []
    
    def clear_cache(self) -> bool:
        """Clear the cache"""
        try:
            with open(self.cache_path, 'w') as f:
                json.dump([], f)
            logger.info("Cache cleared")
            return True
        
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
            return False
    
    # Favorites methods
    
    def add_to_favorites(self, joke: Dict) -> bool:
        """Add joke to favorites"""
        try:
            with open(self.favorites_path, 'r') as f:
                favorites = json.load(f)
            
            # Check if already in favorites
            if any(j.get('joke') == joke.get('joke') for j in favorites):
                logger.info("Joke already in favorites")
                return False
            
            # Check max favorites
            if len(favorites) >= MAX_FAVORITES:
                logger.warning(f"Favorites limit ({MAX_FAVORITES}) reached")
                return False
            
            joke['added_to_favorites'] = datetime.now().isoformat()
            favorites.append(joke)
            
            with open(self.favorites_path, 'w') as f:
                json.dump(favorites, f, indent=2)
            
            logger.info(f"Added joke to favorites")
            return True
        
        except Exception as e:
            logger.error(f"Error adding to favorites: {e}")
            return False
    
    def get_favorites(self) -> List[Dict]:
        """Get all favorite jokes"""
        try:
            with open(self.favorites_path, 'r') as f:
                return json.load(f)
        
        except Exception as e:
            logger.error(f"Error reading favorites: {e}")
            return []
    
    def remove_from_favorites(self, joke_text: str) -> bool:
        """Remove joke from favorites"""
        try:
            with open(self.favorites_path, 'r') as f:
                favorites = json.load(f)
            
            favorites = [
                j for j in favorites
                if j.get('joke') != joke_text
            ]
            
            with open(self.favorites_path, 'w') as f:
                json.dump(favorites, f, indent=2)
            
            logger.info("Removed joke from favorites")
            return True
        
        except Exception as e:
            logger.error(f"Error removing from favorites: {e}")
            return False
    
    def is_favorite(self, joke_text: str) -> bool:
        """Check if joke is in favorites"""
        try:
            favorites = self.get_favorites()
            return any(j.get('joke') == joke_text for j in favorites)
        
        except Exception as e:
            logger.error(f"Error checking favorite: {e}")
            return False
    
    def clear_favorites(self) -> bool:
        """Clear all favorites"""
        try:
            with open(self.favorites_path, 'w') as f:
                json.dump([], f)
            logger.info("Favorites cleared")
            return True
        
        except Exception as e:
            logger.error(f"Error clearing favorites: {e}")
            return False
    
    # Statistics methods
    
    def get_statistics(self) -> Dict:
        """Get storage statistics"""
        try:
            cache = self.get_cache()
            favorites = self.get_favorites()
            
            categories = {}
            for joke in cache:
                cat = joke.get('category', 'Unknown')
                categories[cat] = categories.get(cat, 0) + 1
            
            return {
                'total_cached': len(cache),
                'total_favorites': len(favorites),
                'max_favorites': MAX_FAVORITES,
                'categories': categories
            }
        
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}
