// Random Joke Generator - Frontend JavaScript

const API_URL = '/api';

// DOM Elements
const categorySelect = document.getElementById('category-select');
const getJokeBtn = document.getElementById('get-joke-btn');
const jokeContainer = document.getElementById('joke-container');
const jokeText = document.getElementById('joke-text');
const jokeSource = document.getElementById('joke-source');
const jokeCategory = document.getElementById('joke-category');
const favBtn = document.getElementById("fav-btn");
const copyBtn = document.getElementById('copy-btn');
const shareBtn = document.getElementById('share-btn');
const searchInput = document.getElementById('search-input');
const searchBtn = document.getElementById('search-btn');
const jokesList = document.getElementById('jokes-list');

// Event listeners
if (getJokeBtn) {
    getJokeBtn.addEventListener('click', fetchJoke);
}

if (favBtn) {
    favBtn.addEventListener('click', toggleFavorite);
}

if (copyBtn) {
    copyBtn.addEventListener('click', copyToClipboard);
}

if (shareBtn) {
    shareBtn.addEventListener('click', shareJoke);
}

if (searchBtn) {
    searchBtn.addEventListener('click', searchJokes);
}

if (searchInput) {
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') searchJokes();
    });
}

// Functions

let currentJoke = null;

async function fetchJoke() {
    try {
        const category = categorySelect?.value || '';
        let url = `${API_URL}/joke`;
        if (category) {
            url += `?category=${encodeURIComponent(category)}`;
        }

        showLoading();
        const response = await fetch(url);
        const data = await response.json();

        if (data.success) {
            currentJoke = data.joke;
            displayJoke(data.joke);
            updateFavButton();
        } else {
            showError('Failed to fetch joke');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Error fetching joke');
    }
}

function displayJoke(joke) {
    if (!jokeContainer) return;

    jokeText.textContent = joke.joke || 'No joke text available';
    jokeSource.textContent = `Source: ${joke.source || 'Unknown'}`;
    jokeCategory.textContent = joke.category || 'General';

    jokeContainer.style.display = 'block';
}

async function toggleFavorite() {
    if (!currentJoke) return;

    try {
        if (currentJoke.is_favorite) {
            // Remove from favorites
            const response = await fetch(
                `${API_URL}/favorites/${encodeURIComponent(currentJoke.joke)}`,
                { method: 'DELETE' }
            );
            const data = await response.json();
            if (data.success) {
                currentJoke.is_favorite = false;
                updateFavButton();
                showToast('Removed from favorites');
            }
        } else {
            // Add to favorites
            const response = await fetch(`${API_URL}/favorites`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(currentJoke)
            });
            const data = await response.json();
            if (data.success) {
                currentJoke.is_favorite = true;
                updateFavButton();
                showToast('Added to favorites');
            }
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Failed to update favorites');
    }
}

function updateFavButton() {
    if (!favBtn) return;
    if (currentJoke?.is_favorite) {
        favBtn.textContent = '❤️';
        favBtn.style.color = '#e74c3c';
    } else {
        favBtn.textContent = '🤍';
        favBtn.style.color = '#999';
    }
}

function copyToClipboard() {
    if (!currentJoke) return;

    navigator.clipboard.writeText(currentJoke.joke).then(() => {
        showToast('Copied to clipboard!');
    }).catch(err => {
        console.error('Error copying:', err);
        showError('Failed to copy to clipboard');
    });
}

function shareJoke() {
    if (!currentJoke) return;

    if (navigator.share) {
        navigator.share({
            title: 'Check out this joke!',
            text: currentJoke.joke
        }).catch(err => console.error('Error sharing:', err));
    } else {
        copyToClipboard();
    }
}

async function searchJokes() {
    try {
        const query = searchInput.value.trim();
        if (!query) {
            showError('Enter search keyword');
            return;
        }

        showLoading();
        const response = await fetch(`${API_URL}/search?q=${encodeURIComponent(query)}`);
        const data = await response.json();

        if (data.success) {
            displayJokesList(data.results);
        } else {
            showError(data.error || 'Search failed');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Error searching jokes');
    }
}

function displayJokesList(jokes) {
    if (!jokesList) return;

    if (jokes.length === 0) {
        jokesList.innerHTML = '<div class="empty-state"><div class="empty-state-icon">😕</div><p>No jokes found</p></div>';
        return;
    }

    jokesList.innerHTML = jokes.map(joke => `
        <div class="joke-item">
            <div class="joke-item-text">${escapeHtml(joke.joke)}</div>
            <div class="joke-item-meta">
                <div>
                    <span class="joke-category">${joke.category}</span>
                    <small style="color: #999; margin-left: 10px;">Source: ${joke.source}</small>
                </div>
                <div class="joke-item-actions">
                    <button class="btn-icon" onclick="copyText('${escapeHtml(joke.joke)}')">📋</button>
                    <button class="btn-icon" onclick="setAsFavorite('${escapeHtml(JSON.stringify(joke).replace(/'/g, "\\'"))}')">🤍</button>
                </div>
            </div>
        </div>
    `).join('');
}

async function setAsFavorite(jokeJson) {
    try {
        const joke = JSON.parse(jokeJson.replace(/\\'/g, "'"));
        const response = await fetch(`${API_URL}/favorites`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(joke)
        });
        const data = await response.json();
        if (data.success) {
            showToast('Added to favorites!');
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

function copyText(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('Copied!');
    }).catch(() => {
        showError('Copy failed');
    });
}

// Utility functions

function showLoading() {
    if (jokeText) jokeText.textContent = '⏳ Loading...';
}

function showToast(message) {
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.textContent = message;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 3000);
}

function showError(message) {
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.style.background = '#e74c3c';
    toast.textContent = '❌ ' + message;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 3000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Initialize
if (getJokeBtn) {
    fetchJoke();
}
