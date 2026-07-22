# Random Joke Generator

A fun application that fetches random jokes from external APIs and displays them with various features.

## Features

✅ **Random Joke Generation** - Fetch jokes from multiple external APIs  
✅ **Multiple Joke Categories** - Programming, knock-knock, general, etc.  
✅ **Joke Caching** - Store favorite jokes locally  
✅ **Search Functionality** - Search jokes by keywords  
✅ **History Tracking** - View previously fetched jokes  
✅ **Joke Sharing** - Copy jokes to clipboard  
✅ **Web UI** - Beautiful Flask-based interface  
✅ **REST API** - Full API for accessing jokes  
✅ **Error Handling** - Graceful fallback mechanisms  
✅ **Rate Limiting** - Prevent API abuse  

## Project Structure

```
.
├── app.py                      # Main Flask application
├── joke_api.py                 # External API handlers
├── storage.py                  # Local storage manager
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── templates/
│   ├── base.html              # Base template
│   ├── index.html             # Main page
│   └── favorites.html         # Favorites page
├── static/
│   ├── css/style.css          # Stylesheet
│   └── js/app.js              # Frontend JavaScript
└── data/
    ├── jokes.json             # Cached jokes
    └── favorites.json         # Favorite jokes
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

- **Get Random Joke**: Click "New Joke" button
- **Select Category**: Choose joke type (Programming, Knock-knock, General)
- **Search Jokes**: Use search box to find jokes
- **Save Favorite**: Click heart icon to save joke
- **View History**: See all previously fetched jokes
- **Copy to Clipboard**: Click copy icon

### REST API

**Get random joke:**
```bash
curl http://localhost:5000/api/joke
```

**Get joke by category:**
```bash
curl http://localhost:5000/api/joke?category=programming
```

**Get favorites:**
```bash
curl http://localhost:5000/api/favorites
```

**Add to favorites:**
```bash
curl -X POST http://localhost:5000/api/favorites \
  -H "Content-Type: application/json" \
  -d '{"joke": "Why did the programmer quit?"}'
```

## Supported APIs

1. **JokeAPI** - Programming, Miscellaneous, Dark, Pun, Spooky, Christmas jokes
2. **Official Joke API** - General jokes and knock-knock jokes
3. **Ninja Jokes API** - Random jokes
4. **Dad Jokes API** - Dad jokes

## Configuration

Edit `config.py` to customize:
- Default joke category
- Cache settings
- API timeout values
- Rate limiting

## License

MIT
