"""Video filters: each takes an RGB uint8 frame and returns an RGB uint8 frame."""
import numpy as np
from PIL import Image, ImageFilter


def _clip(a):
    return np.clip(a, 0, 255).astype("uint8")


def none(f): return f
def grayscale(f):
    g = f.mean(axis=2, keepdims=True)
    return _clip(np.repeat(g, 3, axis=2))
def sepia(f):
    m = np.array([[.393, .769, .189], [.349, .686, .168], [.272, .534, .131]])
    return _clip(f @ m.T)
def warm(f):
    o = f.astype("float32"); o[..., 0] *= 1.15; o[..., 2] *= 0.88
    return _clip(o)
def cool(f):
    o = f.astype("float32"); o[..., 2] *= 1.15; o[..., 0] *= 0.88
    return _clip(o)
def bright(f): return _clip(f.astype("float32") * 1.25 + 10)
def dark(f): return _clip(f.astype("float32") * 0.7)
def contrast(f): return _clip((f.astype("float32") - 128) * 1.4 + 128)
def vivid(f):
    o = f.astype("float32"); g = o.mean(axis=2, keepdims=True)
    return _clip(g + (o - g) * 1.6)
def blur(f): return np.array(Image.fromarray(f).filter(ImageFilter.GaussianBlur(4)))
def vintage(f):
    s = sepia(f).astype("float32")
    h, w = s.shape[:2]
    y, x = np.ogrid[:h, :w]
    d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    return _clip(s * (1 - 0.45 * np.clip(d, 0, 1.2) ** 2)[..., None])
def invert(f): return 255 - f

FILTERS = {
    "None": none, "Black & White": grayscale, "Sepia": sepia, "Warm": warm,
    "Cool": cool, "Bright": bright, "Dark": dark, "High Contrast": contrast,
    "Vivid": vivid, "Blur": blur, "Vintage": vintage, "Invert": invert,
}
