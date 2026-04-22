"""
Shared Spotify logic used by both the CLI and the web UI.
"""

import os
import sys
from datetime import datetime
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    sys.exit("Missing dependency. Install it with:\n    pip install -r requirements.txt")

try:
    import spotipy
    from spotipy.oauth2 import SpotifyOAuth
except ImportError:
    sys.exit("Missing dependency. Install it with:\n    pip install -r requirements.txt")

# Load .env from the project root (the folder this file lives in)
load_dotenv(Path(__file__).parent / ".env")

CLIENT_ID = os.environ.get("SPOTIPY_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("SPOTIPY_CLIENT_SECRET", "")
REDIRECT_URI = os.environ.get(
    "SPOTIPY_REDIRECT_URI", "http://127.0.0.1:8888/callback"
)

SCOPE = "user-library-read"


def get_client(open_browser: bool = True):
    """Authenticate with Spotify and return an API client."""
    if not CLIENT_ID or not CLIENT_SECRET:
        raise RuntimeError(
            "Spotify credentials not found. Set SPOTIPY_CLIENT_ID and "
            "SPOTIPY_CLIENT_SECRET environment variables."
        )

    auth = SpotifyOAuth(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        redirect_uri=REDIRECT_URI,
        scope=SCOPE,
        cache_path=".spotify_cache",
        open_browser=open_browser,
    )
    return spotipy.Spotify(auth_manager=auth)


def fetch_all_liked(sp, progress=None):
    """Pull every liked song. Calls progress(loaded, total) if provided."""
    items = []
    limit = 50
    offset = 0
    while True:
        page = sp.current_user_saved_tracks(limit=limit, offset=offset)
        batch = page.get("items", [])
        if not batch:
            break
        items.extend(batch)
        if progress:
            progress(len(items), page.get("total", len(items)))
        if len(batch) < limit:
            break
        offset += limit
    return items


def format_added_at(raw: str) -> str:
    try:
        dt = datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ")
        return dt.strftime("%B %d, %Y at %I:%M %p UTC")
    except (ValueError, TypeError):
        return raw or "unknown"


def song_at(items, index_one_based: int):
    """Return a dict describing the song at position index_one_based,
    or None if out of range. #1 is the most recently added."""
    idx = index_one_based - 1
    if idx < 0 or idx >= len(items):
        return None

    entry = items[idx]
    track = entry.get("track") or {}
    album = track.get("album") or {}
    images = album.get("images") or []
    image_url = images[0]["url"] if images else None

    return {
        "position": index_one_based,
        "total": len(items),
        "title": track.get("name", "(unknown title)"),
        "artist": ", ".join(a["name"] for a in track.get("artists", [])),
        "album": album.get("name", "(unknown album)"),
        "added_at": format_added_at(entry.get("added_at", "")),
        "spotify_url": (track.get("external_urls") or {}).get("spotify"),
        "image_url": image_url,
    }
