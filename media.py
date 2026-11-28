"""Which photos/videos M-edits accepts, and how they are loaded."""
import numpy as np
from PIL import Image, ImageOps, ImageFilter
from moviepy.editor import VideoFileClip, ImageClip, CompositeVideoClip

VIDEO_EXT = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".3gp",
             ".mpg", ".mpeg", ".wmv", ".flv", ".gif"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}

try:  # iPhone photos (.heic) - optional
    from pillow_heif import register_heif_opener
    register_heif_opener()
    IMAGE_EXT |= {".heic", ".heif"}
except ImportError:
    pass

CANVASES = {
    "9:16 Reels/Shorts (1080x1920)": (1080, 1920),
    "16:9 YouTube (1920x1080)": (1920, 1080),
    "1:1 Square (1080x1080)": (1080, 1080),
    "4:5 Instagram (1080x1350)": (1080, 1350),
}


def kind(path):
    ext = "." + path.lower().rsplit(".", 1)[-1]
    if ext in VIDEO_EXT: return "video"
    if ext in IMAGE_EXT: return "image"
    return None


def dialog_filetypes():
    v = " ".join("*" + e for e in sorted(VIDEO_EXT))
    i = " ".join("*" + e for e in sorted(IMAGE_EXT))
    return [("Photos & Videos", v + " " + i), ("Videos", v), ("Photos", i)]


def _fit_photo(path, size):
    """Photo centered on a blurred copy of itself (CapCut style), no cropping."""
    W, H = size
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    bg = ImageOps.fit(im, size).filter(ImageFilter.GaussianBlur(30))
    fg = ImageOps.contain(im, size)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return np.array(bg)


def load(path, size, photo_seconds=3.0, zoom=True):
    """Return a clip exactly `size` big (photo or video)."""
    W, H = size
    if kind(path) == "image":
        c = ImageClip(_fit_photo(path, size)).set_duration(photo_seconds)
        if zoom:  # slow zoom-in
            c = CompositeVideoClip(
                [c.resize(lambda t: 1 + 0.05 * t / photo_seconds).set_position("center")],
                size=size).set_duration(photo_seconds)
        return c
    v = VideoFileClip(path)
    scale = min(W / v.w, H / v.h)
    r = v.resize(scale)
    comp = CompositeVideoClip([r.set_position("center")], size=size).set_duration(v.duration)
    return comp.set_audio(v.audio)
