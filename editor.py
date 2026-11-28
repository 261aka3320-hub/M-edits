"""Core editing engine (MoviePy 1.0.x). Mixes photos and videos on one timeline."""
from moviepy.editor import (VideoFileClip, AudioFileClip, ImageClip, CompositeVideoClip,
                            CompositeAudioClip, concatenate_videoclips, vfx)
from filters import FILTERS
from lyrics_styles import render, parse_lyrics
import media


def build(media_paths, out_path, canvas="9:16 Reels/Shorts (1080x1920)", photo_seconds=3.0,
          fade=True, filter_name="None", lyrics_raw="", style="Classic White",
          audio_path=None, music_volume=1.0, keep_original_audio=True,
          trim_start=0.0, trim_end=None, speed=1.0, position="bottom", font_size=None):
    size = media.CANVASES[canvas]
    clips = [media.load(p, size, photo_seconds) for p in media_paths]
    if fade and len(clips) > 1:
        clips = [c.crossfadein(0.4) for c in clips]
        clip = concatenate_videoclips(clips, method="compose", padding=-0.4)
    else:
        clip = concatenate_videoclips(clips, method="compose")

    end = min(trim_end or clip.duration, clip.duration)
    if trim_start or end < clip.duration:
        clip = clip.subclip(trim_start, end)
    if speed != 1.0:
        clip = clip.fx(vfx.speedx, speed)

    fn = FILTERS[filter_name]
    if fn is not FILTERS["None"]:
        clip = clip.fl_image(fn)

    layers = [clip]
    for s, e, text in parse_lyrics(lyrics_raw, clip.duration):
        rgba = render(text, clip.w, style, font_size)
        rgb = ImageClip(rgba[..., :3])
        mask = ImageClip(rgba[..., 3] / 255.0, ismask=True)
        t = rgb.set_mask(mask).set_start(s).set_duration(max(0.2, e - s))
        t = t.crossfadein(0.2).crossfadeout(0.2)
        y = {"top": 60, "center": (clip.h - rgba.shape[0]) // 2}.get(
            position, clip.h - rgba.shape[0] - 120)
        layers.append(t.set_position(("center", y)))

    final = CompositeVideoClip(layers, size=size)

    tracks = []
    if keep_original_audio and clip.audio:
        tracks.append(clip.audio)
    if audio_path:
        m = AudioFileClip(audio_path).volumex(music_volume)
        if m.duration > final.duration:
            m = m.subclip(0, final.duration)
        tracks.append(m.audio_fadeout(1.0))
    if tracks:
        final = final.set_audio(CompositeAudioClip(tracks))

    final.write_videofile(out_path, codec="libx264", audio_codec="aac",
                          fps=30, threads=4, logger=None)
    return out_path
