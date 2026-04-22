"""
Spotify Liked Songs Browser -- Web UI
-------------------------------------
A tiny Flask app. Run it, open http://127.0.0.1:5000 in your browser,
type a number, see the song.

Usage:
  pip install -r requirements.txt
  python app.py
"""

from flask import Flask, jsonify, render_template_string, request

from spotify_core import get_client, fetch_all_liked, song_at


app = Flask(__name__)

# Lazy-loaded cache so we only fetch once per server run.
_state = {"items": None, "sp": None}


def ensure_loaded():
    if _state["sp"] is None:
        _state["sp"] = get_client(open_browser=True)
    if _state["items"] is None:
        _state["items"] = fetch_all_liked(_state["sp"])
    return _state["items"]


INDEX_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Liked Songs Browser</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    :root {
      --bg: #121212;
      --card: #181818;
      --card-2: #222;
      --text: #fff;
      --muted: #b3b3b3;
      --accent: #1DB954;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: linear-gradient(180deg, #1f1f1f 0%, var(--bg) 100%);
      color: var(--text);
      min-height: 100vh;
      display: flex;
      justify-content: center;
      padding: 40px 20px;
    }
    .wrap { width: 100%; max-width: 560px; }
    h1 { margin: 0 0 4px; font-size: 28px; }
    .sub { color: var(--muted); margin-bottom: 24px; font-size: 14px; }
    .total { color: var(--accent); font-weight: 600; }
    .card {
      background: var(--card);
      padding: 20px;
      border-radius: 12px;
      margin-bottom: 16px;
    }
    label { display: block; font-size: 13px; color: var(--muted); margin-bottom: 8px; }
    .row { display: flex; gap: 8px; }
    input[type="number"] {
      flex: 1;
      background: var(--card-2);
      color: var(--text);
      border: 1px solid #333;
      padding: 12px 14px;
      border-radius: 8px;
      font-size: 16px;
      outline: none;
    }
    input[type="number"]:focus { border-color: var(--accent); }
    button {
      background: var(--accent);
      color: #000;
      font-weight: 700;
      border: 0;
      padding: 0 20px;
      border-radius: 999px;
      cursor: pointer;
      font-size: 15px;
    }
    button:hover { filter: brightness(1.1); }
    button:disabled { opacity: 0.5; cursor: not-allowed; }
    .song {
      display: flex;
      gap: 16px;
      align-items: flex-start;
    }
    .song img {
      width: 120px; height: 120px; border-radius: 6px; flex-shrink: 0;
      background: #333;
    }
    .song .meta { flex: 1; min-width: 0; }
    .song h2 {
      margin: 0 0 4px; font-size: 20px;
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    .song .artist { color: var(--text); margin-bottom: 2px; }
    .song .album { color: var(--muted); font-size: 14px; margin-bottom: 12px; }
    .song .added { color: var(--muted); font-size: 13px; margin-bottom: 12px; }
    .song a {
      color: var(--accent); text-decoration: none; font-size: 14px;
    }
    .song a:hover { text-decoration: underline; }
    .error { color: #ff6b6b; font-size: 14px; }
    .hint {
      color: var(--muted); font-size: 12px; margin-top: 8px;
    }
    #loading { color: var(--muted); }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Your Liked Songs</h1>
    <div class="sub">
      You have <span class="total" id="total">{{ total }}</span> liked songs.
      <br>Type a number (1 = most recently added) to look it up.
    </div>

    <div class="card">
      <label for="num">Song number</label>
      <div class="row">
        <input id="num" type="number" min="1" max="{{ total }}" placeholder="e.g. 7" autofocus>
        <button id="go">Show</button>
      </div>
      <div class="hint">Press Enter to look up.</div>
      <div id="err" class="error" style="margin-top:10px"></div>
    </div>

    <div id="result"></div>
  </div>

<script>
  const input = document.getElementById('num');
  const btn = document.getElementById('go');
  const err = document.getElementById('err');
  const out = document.getElementById('result');

  async function lookup() {
    err.textContent = '';
    const n = parseInt(input.value, 10);
    if (!n || n < 1) {
      err.textContent = 'Enter a valid number.';
      return;
    }
    btn.disabled = true;
    btn.textContent = '...';
    try {
      const r = await fetch('/api/song?n=' + n);
      const data = await r.json();
      if (!r.ok) {
        err.textContent = data.error || 'Something went wrong.';
        out.innerHTML = '';
        return;
      }
      renderSong(data);
    } catch (e) {
      err.textContent = 'Network error: ' + e.message;
    } finally {
      btn.disabled = false;
      btn.textContent = 'Show';
    }
  }

  function renderSong(s) {
    const img = s.image_url
      ? `<img src="${s.image_url}" alt="album art">`
      : `<img alt="">`;
    const link = s.spotify_url
      ? `<a href="${s.spotify_url}" target="_blank" rel="noopener">Open in Spotify &rarr;</a>`
      : '';
    out.innerHTML = `
      <div class="card song">
        ${img}
        <div class="meta">
          <h2>${escapeHtml(s.title)}</h2>
          <div class="artist">${escapeHtml(s.artist)}</div>
          <div class="album">${escapeHtml(s.album)}</div>
          <div class="added">Added ${escapeHtml(s.added_at)}</div>
          <div class="added">#${s.position} of ${s.total}</div>
          ${link}
        </div>
      </div>
    `;
  }

  function escapeHtml(t) {
    return String(t ?? '').replace(/[&<>"']/g, c => ({
      '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'
    }[c]));
  }

  btn.addEventListener('click', lookup);
  input.addEventListener('keydown', e => { if (e.key === 'Enter') lookup(); });
</script>
</body>
</html>
"""


@app.route("/")
def index():
    items = ensure_loaded()
    return render_template_string(INDEX_HTML, total=len(items))


@app.route("/api/song")
def api_song():
    items = ensure_loaded()
    try:
        n = int(request.args.get("n", ""))
    except ValueError:
        return jsonify({"error": "n must be an integer"}), 400

    song = song_at(items, n)
    if song is None:
        return jsonify(
            {"error": f"Out of range. Enter a number from 1 to {len(items)}."}
        ), 404
    return jsonify(song)


if __name__ == "__main__":
    # Preload at startup so the first page view is fast.
    print("Authenticating and loading your Liked Songs...")
    ensure_loaded()
    print(f"Loaded {len(_state['items'])} songs.")
    print("Open http://127.0.0.1:5000 in your browser.")
    app.run(host="127.0.0.1", port=5000, debug=False)
