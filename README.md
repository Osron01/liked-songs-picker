# Spotify Liked Songs Browser

Browse your Spotify Liked Songs by position number. `#1` is the most recently liked song.

Ships in two flavors that share the same core:

- **CLI** — `spotify_liked_songs.py`: simple terminal program.
- **Web UI** — `app.py`: local Flask server with a dark, Spotify-style page.

---

## Project files

| File | What it does |
| --- | --- |
| `spotify_core.py` | Shared auth + fetch logic. Not run directly. |
| `spotify_liked_songs.py` | CLI entry point. |
| `app.py` | Flask web UI entry point. |
| `requirements.txt` | Python dependencies. |
| `.env` | Your Spotify credentials (never committed to git). |

---

## Why there's no "link" for Liked Songs

Spotify does not expose your Liked Songs library as a shareable playlist URL. The only way to read it is through the Spotify Web API, which requires a one-time OAuth login. That's what these programs do. The login token is cached in `.spotify_cache`, so you only sign in once.

---

## 1. Create a Spotify Developer app (one time, free)

1. Go to <https://developer.spotify.com/dashboard> and log in.
2. Click **Create app**.
3. Fill in:
   - **App name:** anything (e.g. `liked-songs-browser`)
   - **App description:** anything
   - **Redirect URI:** `http://127.0.0.1:8888/callback` — this exact value
   - Accept the terms, click **Save**.
4. On your app's page, click **Settings** and copy:
   - **Client ID**
   - **Client secret** (click "View client secret")

---

## 2. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 3. Set your credentials

Copy the `.env.example` file to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Then open `.env` and replace the placeholder values:

```
SPOTIPY_CLIENT_ID=your_client_id_here
SPOTIPY_CLIENT_SECRET=your_client_secret_here
SPOTIPY_REDIRECT_URI=http://127.0.0.1:8888/callback
```

The `.env` file is loaded automatically on startup and is never committed to git.

---

## 4a. Run the CLI

```bash
python spotify_liked_songs.py
```

On the first run, a browser tab opens asking you to approve read access. Approve it, then paste the URL from the address bar back into the terminal when prompted.

```
You have 1234 liked songs.
Enter a number (1-1234): 7

  #7 of 1234
  Title:    Bohemian Rhapsody
  Artist:   Queen
  Album:    A Night at the Opera
  Added on: March 14, 2024 at 10:17 PM UTC
```

Type `q` to quit.

---

## 4b. Run the Web UI

```bash
python app.py
```

It will authenticate, pre-load your liked songs, and print:

```
Open http://127.0.0.1:5000 in your browser.
```

Open that URL. You'll see a dark page with a number box. Type a number, hit **Show** (or press Enter), and you'll see the song title, artist, album art, date added, and a link to open it in Spotify.

Stop the server with `Ctrl+C`.

---

## Troubleshooting

- **"Spotify credentials not found"** — make sure `.env` exists in the project folder with your `SPOTIPY_CLIENT_ID` and `SPOTIPY_CLIENT_SECRET` filled in.
- **"INVALID_CLIENT: Invalid redirect URI"** — your Spotify app's Redirect URI must match `SPOTIPY_REDIRECT_URI` exactly (including `http://` and port `8888`).
- **Port 5000 already in use (macOS)** — macOS AirPlay Receiver uses port 5000. Either disable it in *System Settings → General → AirDrop & Handoff*, or change the port at the bottom of `app.py`.
- **Browser opens a blank/error page during login** — that's expected. Just copy the full URL from the address bar back into the terminal.
- **Switch Spotify accounts** — delete the `.spotify_cache` file and re-run.