"""Lyric / caption styles, rendered with Pillow (no ImageMagick needed)."""
import re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

STYLES = {
    "Classic White": dict(fill=(255, 255, 255), stroke=(0, 0, 0), sw=3),
    "Neon Pink":     dict(fill=(255, 255, 255), stroke=(255, 20, 147), sw=2, glow=(255, 20, 147)),
    "Neon Blue":     dict(fill=(255, 255, 255), stroke=(0, 200, 255), sw=2, glow=(0, 200, 255)),
    "Karaoke Yellow": dict(fill=(255, 235, 59), stroke=(0, 0, 0), sw=5),
    "Gold":          dict(fill=(255, 215, 0), stroke=(90, 50, 0), sw=3),
    "Boxed":         dict(fill=(255, 255, 255), stroke=None, sw=0, box=(0, 0, 0, 180)),
    "Minimal Shadow": dict(fill=(255, 255, 255), stroke=None, sw=0, shadow=True),
    "Bold Red":      dict(fill=(255, 60, 60), stroke=(255, 255, 255), sw=4, big=1.25),
}

_FONTS = ["arialbd.ttf", "Arial Bold.ttf", "Arial.ttf", "DejaVuSans-Bold.ttf",
          "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def _font(size):
    for f in _FONTS:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render(text, width, style_name, base_size=None):
    """Return an RGBA numpy array (h, w, 4) with the styled text centered."""
    st = STYLES[style_name]
    size = int((base_size or width // 16) * st.get("big", 1.0))
    font = _font(size)
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    # word-wrap by pixel width
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if probe.textlength(t, font=font) <= width * 0.9 or not cur:
            cur = t
        else:
            lines.append(cur); cur = word
    lines.append(cur)
    lh = int(size * 1.3)
    pad = size
    h = lh * len(lines) + pad * 2
    img = Image.new("RGBA", (width, h), (0, 0, 0, 0))

    def draw_lines(d, fill, stroke=None, sw=0, dx=0, dy=0):
        for i, ln in enumerate(lines):
            w = d.textlength(ln, font=font)
            d.text(((width - w) / 2 + dx, pad + i * lh + dy), ln, font=font,
                   fill=fill, stroke_fill=stroke, stroke_width=sw)

    if st.get("box"):
        maxw = max(probe.textlength(l, font=font) for l in lines)
        x0, x1 = (width - maxw) / 2 - 20, (width + maxw) / 2 + 20
        ImageDraw.Draw(img).rounded_rectangle(
            [x0, pad - 10, x1, pad + lh * len(lines) + 5], 18, fill=st["box"])
    if st.get("glow"):
        g = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw_lines(ImageDraw.Draw(g), st["glow"] + (255,), st["glow"], 6)
        g = g.filter(ImageFilter.GaussianBlur(10))
        img = Image.alpha_composite(img, g)
    if st.get("shadow"):
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw_lines(ImageDraw.Draw(sh), (0, 0, 0, 200), dx=3, dy=3)
        img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(img)
    draw_lines(d, st["fill"] + (255,), st.get("stroke"), st.get("sw", 0))
    return np.array(img)


def _secs(s):
    parts = [float(p) for p in s.split(":")]
    return sum(p * 60 ** i for i, p in enumerate(reversed(parts)))


def parse_lyrics(raw, total_duration):
    """Accepts two formats, one line each:
         [01:05.20] lyric line         (LRC; ends where next line starts)
         00:05-00:09 lyric line        (explicit start-end)
       Returns [(start, end, text), ...]"""
    out, lrc = [], []
    for line in raw.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.match(r"\[(\d+:\d+(?:\.\d+)?)\]\s*(.*)", line)
        if m:
            lrc.append((_secs(m.group(1)), m.group(2))); continue
        m = re.match(r"(\d+:\d+(?:\.\d+)?)\s*-\s*(\d+:\d+(?:\.\d+)?)\s+(.*)", line)
        if m:
            out.append((_secs(m.group(1)), _secs(m.group(2)), m.group(3)))
    for i, (s, t) in enumerate(lrc):
        e = lrc[i + 1][0] if i + 1 < len(lrc) else min(s + 4, total_duration)
        if t:
            out.append((s, e, t))
    return [x for x in out if x[0] < total_duration]
