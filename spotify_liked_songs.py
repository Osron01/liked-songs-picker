"""
Spotify Liked Songs Browser -- CLI
----------------------------------
Look up any song in your Spotify Liked Songs library by position number.
#1 is the most recently liked song.

Usage:
  python spotify_liked_songs.py
"""

import sys

from spotify_core import get_client, fetch_all_liked, song_at


def _progress(loaded, total):
    sys.stdout.write(f"\r  loaded {loaded} / {total}")
    sys.stdout.flush()


def show_song(items, n):
    song = song_at(items, n)
    if song is None:
        print(f"Out of range. Enter a number from 1 to {len(items)}.")
        return
    print()
    print(f"  #{song['position']} of {song['total']}")
    print(f"  Title:    {song['title']}")
    print(f"  Artist:   {song['artist']}")
    print(f"  Album:    {song['album']}")
    print(f"  Added on: {song['added_at']}")
    print()


def main():
    try:
        sp = get_client()
    except RuntimeError as e:
        sys.exit(str(e))

    print("Fetching your Liked Songs...")
    items = fetch_all_liked(sp, progress=_progress)
    print()  # newline after progress

    if not items:
        print("No liked songs found on this account.")
        return

    total = len(items)
    print(f"You have {total} liked songs.")
    print("Note: #1 is the MOST RECENTLY added song.")
    print("Type a number to look one up, or 'q' to quit.\n")

    while True:
        raw = input(f"Enter a number (1-{total}): ").strip()
        if raw.lower() in {"q", "quit", "exit"}:
            print("Bye!")
            return
        if not raw:
            continue
        try:
            n = int(raw)
        except ValueError:
            print("That's not a number. Try again.")
            continue
        show_song(items, n)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBye!")
