#!/usr/bin/env python3
"""
Main Flask Application for Random Joke Generator
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import logging
from io import BytesIO

from config import DEBUG, PORT, HOST, JOKE_CATEGORIES, DEFAULT_CATEGORY
from joke_api import JokeGenerator
from storage import JokeStorage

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

# Initialize joke generator and storage
joke_generator = JokeGenerator()
storage = JokeStorage()

# Web routes

@app.route('/')
def index():
    """Main page"""
    try:
        stats = storage.get_statistics()
        return render_template('index.html',
                             categories=JOKE_CATEGORIES,
                             default_category=DEFAULT_CATEGORY,
                             statistics=stats)
    
    except Exception as e:
        logger.error(f"Error loading index: {e}")
        return f"Error loading page: {e}", 500


@app.route('/favorites')
def favorites():
    """Favorites page"""
    try:
        favorites_list = storage.get_favorites()
        stats = storage.get_statistics()
        
        return render_template('favorites.html',
                             favorites=favorites_list,
                             statistics=stats)
    
    except Exception as e:
        logger.error(f"Error loading favorites: {e}")
        return f"Error loading favorites: {e}", 500


# API endpoints

@app.route('/api/joke', methods=['GET'])
def get_joke():
    """Get a random joke"""
    try:
        category = request.args.get('category')
        
        if category:
            joke = joke_generator.get_category_joke(category)
        else:
            joke = joke_generator.get_random_joke()
        
        if joke:
            # Add to cache
            storage.add_to_cache(joke)
            
            # Check if favorite
            joke['is_favorite'] = storage.is_favorite(joke.get('joke'))
            
            return jsonify({
                'success': True,
                'joke': joke
            })
        
        return jsonify({
            'success': False,
            'error': 'Failed to fetch joke'
        }), 500
    
    except Exception as e:
        logger.error(f"Error fetching joke: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/jokes', methods=['GET'])
def get_multiple_jokes():
    """Get multiple random jokes"""
    try:
        count = request.args.get('count', 5, type=int)
        count = min(count, 20)  # Max 20 jokes
        
        jokes = joke_generator.get_multiple_jokes(count)
        
        # Add favorites status
        for joke in jokes:
            joke['is_favorite'] = storage.is_favorite(joke.get('joke'))
        
        return jsonify({
            'success': True,
            'count': len(jokes),
            'jokes': jokes
        })
    
    except Exception as e:
        logger.error(f"Error fetching jokes: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/search', methods=['GET'])
def search_jokes():
    """Search jokes in cache"""
    try:
        keyword = request.args.get('q', '')
        
        if not keyword:
            return jsonify({
                'success': False,
                'error': 'Search keyword required'
            }), 400
        
        results = storage.search_cache(keyword)
        
        # Add favorites status
        for joke in results:
            joke['is_favorite'] = storage.is_favorite(joke.get('joke'))
        
        return jsonify({
            'success': True,
            'count': len(results),
            'results': results
        })
    
    except Exception as e:
        logger.error(f"Error searching jokes: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/favorites', methods=['GET'])
def get_favorites():
    """Get favorite jokes"""
    try:
        favorites_list = storage.get_favorites()
        
        return jsonify({
            'success': True,
            'count': len(favorites_list),
            'favorites': favorites_list
        })
    
    except Exception as e:
        logger.error(f"Error getting favorites: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/favorites', methods=['POST'])
def add_favorite():
    """Add joke to favorites"""
    try:
        data = request.get_json()
        
        if not data or 'joke' not in data:
            return jsonify({
                'success': False,
                'error': 'Joke data required'
            }), 400
        
        success = storage.add_to_favorites(data)
        
        return jsonify({
            'success': success,
            'message': 'Added to favorites' if success else 'Failed to add to favorites'
        }), 201 if success else 400
    
    except Exception as e:
        logger.error(f"Error adding favorite: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/favorites/<path:joke_text>', methods=['DELETE'])
def remove_favorite(joke_text):
    """Remove joke from favorites"""
    try:
        success = storage.remove_from_favorites(joke_text)
        
        return jsonify({
            'success': success,
            'message': 'Removed from favorites' if success else 'Not found'
        })
    
    except Exception as e:
        logger.error(f"Error removing favorite: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get storage statistics"""
    try:
        stats = storage.get_statistics()
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
    
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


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
    logger.info(f"Starting Joke Generator on {HOST}:{PORT}")
    app.run(debug=DEBUG, host=HOST, port=PORT)
