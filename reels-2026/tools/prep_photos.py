"""Crop + colour-match source photos for the Reels.

Every photo is pulled to the same warm-neutral white point (gray-world on
mid-tones) so consecutive cuts do not jump between blue and yellow casts,
then cropped to the aspect its beat uses.
Usage: python3 prep_photos.py <src_dir> <out_dir>
"""
import sys, os
import numpy as np
from PIL import Image, ImageOps

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

TARGET_RG, TARGET_BG = 1.03, 0.92   # warm neutral
STRENGTH = 0.8

# name: (source, crop box as fractions (x0, y0, x1, y1) or None for auto 9:16, out size)
V = (1350, 2400)
SPECS = {
    'b01': ('d105.jpg', (0.43, 0.14, 0.93, 1.0), V),
    'b02': ('d047.jpg', (0.10, 0.0, 0.85, 1.0), V),
    'b03': ('d102.jpg', (0.0, 0.28, 1.0, 1.0), V),
    'b05': ('d084.jpg', (0.0, 0.08, 1.0, 0.86), (1350, 1440)),
    'b06': ('e1-hatay-026.webp', (0.12, 0.03, 0.88, 1.0), V),
    'b07': ('e1-hatay-010.webp', (0.10, 0.06, 0.90, 1.0), V),
    'b08': ('e1-hatay-010.webp', (0.18, 0.40, 0.82, 1.0), V),
    'b08p': ('e1-hatay-003.webp', (0.0, 0.12, 1.0, 0.92), (1200, 900)),
    'b09': ('e2-adana-008-safe-v1.webp', (0.20, 0.0, 0.80, 1.0), V),
    'b10': ('e2-hatay-004.webp', (0.10, 0.04, 0.90, 1.0), V),
    'b11': ('d075.jpg', (0.0, 0.0, 1.0, 1.0), V),
    'b12': ('d049.jpg', (0.0, 0.22, 0.85, 1.0), V),
    'b15': ('mandal-poster.jpg', None, (1080, 1013)),
}


def fit_box(im, box, size):
    w, h = im.size
    x0, y0, x1, y1 = box[0] * w, box[1] * h, box[2] * w, box[3] * h
    ar = size[0] / size[1]
    bw, bh = x1 - x0, y1 - y0
    # shrink the box to the target aspect, keeping its top edge and centre x
    if bw / bh > ar:
        nw = bh * ar; cx = (x0 + x1) / 2; x0, x1 = cx - nw / 2, cx + nw / 2
    else:
        nh = bw / ar; y1 = y0 + nh
    return im.crop((int(x0), int(y0), int(x1), int(y1))).resize(size, Image.LANCZOS)


def colour_match(im):
    a = np.asarray(im).astype(np.float32) / 255
    lum = a @ np.array([0.2126, 0.7152, 0.0722])
    chroma = a.max(-1) - a.min(-1)
    m = (lum > 0.15) & (lum < 0.85) & (chroma < 0.22)  # ignore green pitch, shirts
    r, g, b = (a[..., i][m].mean() for i in range(3))
    gr = 1 + STRENGTH * (TARGET_RG / (r / g) - 1)
    gb = 1 + STRENGTH * (TARGET_BG / (b / g) - 1)
    gr, gb = np.clip(gr, 0.85, 1.18), np.clip(gb, 0.85, 1.18)
    a[..., 0] *= gr; a[..., 2] *= gb
    # gentle exposure equalisation, never darker than 90% of the original
    mean = (a @ np.array([0.2126, 0.7152, 0.0722])).mean()
    k = np.clip(1 + 0.5 * (0.47 / mean - 1), 0.9, 1.2)
    a *= k
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), (gr, gb, k)


for name, (src, box, size) in SPECS.items():
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, src))).convert('RGB')
    if name == 'b15':
        im = im.crop((300, 290, 860, 815)).resize(size, Image.LANCZOS)
    else:
        im = fit_box(im, box, size)
    im, g = colour_match(im)
    im.save(os.path.join(OUT, name + '.jpg'), quality=92)
    print(name, src, size, 'gains r%.2f b%.2f exp%.2f' % g)
