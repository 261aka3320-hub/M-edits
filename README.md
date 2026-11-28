# M-edits

## Install
    pip install -r requirements.txt
    python main.py

## Allowed from gallery / computer
Photos: JPG, JPEG, PNG, WEBP, BMP, TIFF, HEIC/HEIF (iPhone photos)
Videos: MP4, MOV, MKV, AVI, WEBM, M4V, 3GP, MPG, MPEG, WMV, FLV, GIF
Audio:  MP3, WAV, M4A, AAC, OGG (or Spotify 30s preview)

## Spotify (optional)
Create an app at https://developer.spotify.com/dashboard, then set:
    Windows:   set SPOTIFY_CLIENT_ID=xxx   &  set SPOTIFY_CLIENT_SECRET=yyy
    Mac/Linux: export SPOTIFY_CLIENT_ID=xxx ; export SPOTIFY_CLIENT_SECRET=yyy

## Make a .exe / app
    pip install pyinstaller
    pyinstaller --onefile --windowed main.py
