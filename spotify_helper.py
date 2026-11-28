"""Spotify search + 30-second preview download.

IMPORTANT: Spotify's API does NOT allow downloading full songs (DRM), and
preview_url is missing for many tracks now. If a track has no preview,
use 'Pick local audio' in the app instead (your own mp3/wav/m4a).

Get free keys at https://developer.spotify.com/dashboard and set:
    SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET
"""
import os
import tempfile
import requests


def _client():
    import spotipy
    from spotipy.oauth2 import SpotifyClientCredentials
    cid, secret = os.getenv("SPOTIFY_CLIENT_ID"), os.getenv("SPOTIFY_CLIENT_SECRET")
    if not cid or not secret:
        raise RuntimeError("Set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET first.")
    return spotipy.Spotify(auth_manager=SpotifyClientCredentials(cid, secret))


def search(query, limit=10):
    res = _client().search(q=query, type="track", limit=limit)["tracks"]["items"]
    return [{
        "label": f'{t["name"]} - {", ".join(a["name"] for a in t["artists"])}',
        "preview_url": t.get("preview_url"),
        "url": t["external_urls"]["spotify"],
    } for t in res]


def download_preview(preview_url):
    if not preview_url:
        raise RuntimeError("This track has no preview. Pick a local audio file instead.")
    r = requests.get(preview_url, timeout=30)
    r.raise_for_status()
    path = os.path.join(tempfile.gettempdir(), "m_edits_preview.mp3")
    with open(path, "wb") as f:
        f.write(r.content)
    return path
