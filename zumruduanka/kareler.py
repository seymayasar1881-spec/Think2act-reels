"""Zümrüdüanka ve Kaf Dağı masalı: 15 sinematik kare, film şeridi çerçeveli ve altyazılı."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
OUT = os.path.dirname(os.path.abspath(__file__))
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


# ---------------------------------------------------------------- temel araçlar
def grad(stops, w=W, h=H):
    """Dikey renk geçişi. stops: [(0..1, (r,g,b)), ...]"""
    ys = np.linspace(0, 1, h)
    arr = np.zeros((h, w, 3), np.float32)
    for c in range(3):
        col = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])
        arr[:, :, c] = col[:, None]
    return arr


def glow(arr, cx, cy, r, color, strength=1.0):
    h, w, _ = arr.shape
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    g = np.exp(-d * d * 2.2) * strength
    for c in range(3):
        arr[:, :, c] += g * color[c]
    return arr


def rays(arr, cx, cy, color, n=14, strength=0.18, seed=1):
    h, w, _ = arr.shape
    yy, xx = np.mgrid[0:h, 0:w]
    ang = np.arctan2(yy - cy, xx - cx)
    rnd = random.Random(seed)
    m = np.zeros((h, w), np.float32)
    for _ in range(n):
        a = rnd.uniform(-math.pi, math.pi)
        wd = rnd.uniform(0.02, 0.07)
        m += np.exp(-((np.angle(np.exp(1j * (ang - a)))) / wd) ** 2)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    m *= np.exp(-dist / 700) * strength
    for c in range(3):
        arr[:, :, c] += m * color[c]
    return arr


def to_img(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def layer():
    return Image.new("L", (W, H), 0)


def paste_mask(img, mask, color, blur=0, alpha=1.0):
    if blur:
        mask = mask.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 1:
        mask = mask.point(lambda v: int(v * alpha))
    img.paste(Image.new("RGB", img.size, color), (0, 0), mask)
    return img


def paste_grad_mask(img, mask, stops, blur=0):
    if blur:
        mask = mask.filter(ImageFilter.GaussianBlur(blur))
    img.paste(to_img(grad(stops)), (0, 0), mask)
    return img


def ridge(seed, base, amp, rough=0.55, pts=9):
    rnd = random.Random(seed)
    n = 2 ** pts + 1
    ys = [0.0] * n
    ys[0], ys[-1] = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
    step, scale = n - 1, 1.0
    while step > 1:
        half = step // 2
        for i in range(half, n - 1, step):
            ys[i] = (ys[i - half] + ys[i + half]) / 2 + rnd.uniform(-1, 1) * scale
        scale *= rough
        step = half
    mx = max(abs(v) for v in ys) or 1
    return [(i * W / (n - 1), base - ys[i] / mx * amp) for i in range(n)]


def mountains(img, seed, base, amp, color, blur=0, rough=0.55, peak=None):
    m = layer()
    d = ImageDraw.Draw(m)
    pts = ridge(seed, base, amp, rough)
    if peak:  # tek büyük zirve (Kaf Dağı)
        px, ph, pw = peak
        pts = [(x, min(y, base - ph * max(0, 1 - abs(x - px) / pw) ** 1.3 + (y - base) * 0.3)) for x, y in pts]
    d.polygon(pts + [(W, H), (0, H)], fill=255)
    return paste_mask(img, m, color, blur)


def fog(img, y, height, color, alpha=0.5):
    arr = np.asarray(img).astype(np.float32)
    ys = np.arange(H)
    a = np.exp(-((ys - y) / height) ** 2) * alpha
    for c in range(3):
        arr[:, :, c] = arr[:, :, c] * (1 - a[:, None]) + color[c] * a[:, None]
    return to_img(arr)


def stars(img, n=250, seed=3, maxy=0.6):
    rnd = random.Random(seed)
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * maxy)
        b = rnd.randint(120, 255)
        r = rnd.choice([0.6, 0.8, 1.2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 20)))
    return img


def finish(img, warm=(1.0, 1.0, 1.0), grain=9, vign=0.55, seed=0):
    arr = np.asarray(img).astype(np.float32)
    arr *= np.array(warm, np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    arr *= (1 - vign * np.clip(d - 0.35, 0, 1) ** 1.6)[:, :, None]
    rng = np.random.default_rng(seed)
    arr += rng.normal(0, grain, (H, W, 1))
    # hafif S-eğrisi (sinematik kontrast)
    x = np.clip(arr, 0, 255) / 255
    x = x * x * (3 - 2 * x) * 0.35 + x * 0.65
    return to_img(x * 255)


# ---------------------------------------------------------------- siluetler
def person(d, x, y, h, turban=True, sword=None, arm=None, crown=False, horns=False,
           cape=False, bulk=1.0, lean=0.0):
    """Ayakları (x, y) olan insan/dev silueti. h: boy (px)."""
    s = h / 100.0
    hx = x + lean * s * 8
    # bacaklar
    d.polygon([(x - 7 * s * bulk, y), (x - 3 * s, y - 45 * s), (x + 3 * s, y - 45 * s),
               (x + 7 * s * bulk, y), (x + 2 * s, y), (x, y - 30 * s), (x - 2 * s, y)], fill=255)
    # kaftan / gövde
    d.polygon([(x - 14 * s * bulk, y - 8 * s), (x - 11 * s * bulk + lean * s * 4, y - 70 * s),
               (x + 11 * s * bulk + lean * s * 4, y - 70 * s), (x + 14 * s * bulk, y - 8 * s)], fill=255)
    if cape:
        d.polygon([(hx - 10 * s, y - 70 * s), (hx - 26 * s, y - 5 * s), (hx - 6 * s, y - 8 * s)], fill=255)
    # boyun + baş
    d.rectangle([hx - 3 * s, y - 78 * s, hx + 3 * s, y - 68 * s], fill=255)
    d.ellipse([hx - 7 * s, y - 92 * s, hx + 7 * s, y - 76 * s], fill=255)
    if turban:
        d.ellipse([hx - 10 * s, y - 100 * s, hx + 10 * s, y - 84 * s], fill=255)
        d.ellipse([hx - 3 * s, y - 106 * s, hx + 3 * s, y - 98 * s], fill=255)
    if crown:
        d.polygon([(hx - 9 * s, y - 92 * s), (hx - 9 * s, y - 104 * s), (hx - 4 * s, y - 97 * s),
                   (hx, y - 108 * s), (hx + 4 * s, y - 97 * s), (hx + 9 * s, y - 104 * s), (hx + 9 * s, y - 92 * s)],
                  fill=255)
    if horns:
        d.polygon([(hx - 6 * s, y - 88 * s), (hx - 20 * s, y - 112 * s), (hx - 9 * s, y - 92 * s)], fill=255)
        d.polygon([(hx + 6 * s, y - 88 * s), (hx + 20 * s, y - 112 * s), (hx + 9 * s, y - 92 * s)], fill=255)
    # kollar
    sx, sy = hx, y - 66 * s
    arms = arm or [(-1, 0.35), (1, 0.35)]
    for side, a in arms:
        ex = sx + side * 11 * s * bulk + math.cos(a) * side * 30 * s
        ey = sy - math.sin(a) * 30 * s + 10 * s
        d.line([(sx + side * 9 * s * bulk, sy + 2 * s), (ex, ey)], fill=255, width=max(2, int(7 * s * bulk)))
        d.ellipse([ex - 3 * s, ey - 3 * s, ex + 3 * s, ey + 3 * s], fill=255)
        if sword and side == sword[0]:
            ang = sword[1]
            L = 42 * s
            tx, ty = ex + math.cos(ang) * L, ey - math.sin(ang) * L
            # kavisli pala
            mx, my = (ex + tx) / 2 + math.sin(ang) * 5 * s, (ey + ty) / 2 + math.cos(ang) * 5 * s
            d.line([(ex, ey), (mx, my), (tx, ty)], fill=255, width=max(2, int(3 * s)), joint="curve")
    return (hx, y - 92 * s)


def tree(d, x, y, h, seed=5, spread=1.0, gnarled=False):
    rnd = random.Random(seed)

    def branch(x0, y0, ang, ln, wd, depth):
        x1, y1 = x0 + math.cos(ang) * ln, y0 - math.sin(ang) * ln
        d.line([(x0, y0), (x1, y1)], fill=255, width=max(1, int(wd)))
        if depth == 0:
            return
        for k in range(2 if not gnarled else 3):
            na = ang + rnd.uniform(-0.75, 0.75) * spread
            branch(x1, y1, na, ln * rnd.uniform(0.62, 0.8), wd * 0.68, depth - 1)

    branch(x, y, math.pi / 2, h * 0.32, h * 0.07, 6)
    canopy = []
    if not gnarled:
        for _ in range(70):
            cx = x + rnd.gauss(0, h * 0.28 * spread)
            cy = y - h * 0.72 + rnd.gauss(0, h * 0.15)
            r = rnd.uniform(h * 0.05, h * 0.11)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
            canopy.append((cx, cy, r))
    return canopy


def palace(d, x, y, w, seed=2):
    s = w / 400
    d.rectangle([x - 200 * s, y - 70 * s, x + 200 * s, y], fill=255)
    d.rectangle([x - 90 * s, y - 120 * s, x + 90 * s, y - 70 * s], fill=255)
    d.chord([x - 85 * s, y - 210 * s, x + 85 * s, y - 50 * s], 180, 360, fill=255)
    d.line([(x, y - 130 * s), (x, y - 160 * s)], fill=255, width=max(1, int(3 * s)))
    for sx in (-150, 150):
        d.chord([x + sx * s - 45 * s, y - 130 * s, x + sx * s + 45 * s, y - 40 * s], 180, 360, fill=255)
    for mx in (-215, 215, -120, 120):
        top = 300 if abs(mx) > 200 else 250
        d.rectangle([x + mx * s - 7 * s, y - top * s, x + mx * s + 7 * s, y], fill=255)
        d.rectangle([x + mx * s - 11 * s, y - (top - 64) * s, x + mx * s + 11 * s, y - (top - 70) * s], fill=255)
        d.polygon([(x + mx * s - 8 * s, y - top * s), (x + mx * s, y - (top + 45) * s), (x + mx * s + 8 * s, y - top * s)],
                  fill=255)


def cypress(d, x, y, h):
    d.ellipse([x - h * 0.09, y - h, x + h * 0.09, y], fill=255)


def well(d, x, y, r):
    d.rectangle([x - r, y - r * 0.8, x + r, y], fill=255)
    d.ellipse([x - r, y - r * 0.8 - r * 0.25, x + r, y - r * 0.8 + r * 0.25], fill=255)
    d.line([(x - r * 0.9, y - r * 0.8), (x - r * 0.9, y - r * 2.1)], fill=255, width=int(r * 0.12))
    d.line([(x + r * 0.9, y - r * 0.8), (x + r * 0.9, y - r * 2.1)], fill=255, width=int(r * 0.12))
    d.line([(x - r * 1.05, y - r * 2.1), (x + r * 1.05, y - r * 2.1)], fill=255, width=int(r * 0.14))


def bird(d, cx, cy, span, up=0.6, facing=1, tail=1.0):
    """Zümrüdüanka: dev kanatlı, uzun kuyruklu efsanevi kuş."""
    s = span / 1000
    f = facing
    # gövde
    d.ellipse([cx - 90 * s, cy - 45 * s, cx + 90 * s, cy + 45 * s], fill=255)
    # boyun ve baş
    d.polygon([(cx + f * 60 * s, cy - 25 * s), (cx + f * 130 * s, cy - 110 * s), (cx + f * 155 * s, cy - 95 * s),
               (cx + f * 85 * s, cy + 10 * s)], fill=255)
    hx, hy = cx + f * 150 * s, cy - 115 * s
    d.ellipse([hx - 28 * s, hy - 24 * s, hx + 28 * s, hy + 24 * s], fill=255)
    d.polygon([(hx + f * 20 * s, hy - 10 * s), (hx + f * 75 * s, hy + 8 * s), (hx + f * 18 * s, hy + 14 * s)], fill=255)
    # tepelik
    for k in range(5):
        a = math.pi / 2 + f * (0.3 + k * 0.18)
        d.line([(hx, hy - 15 * s), (hx + math.cos(a) * 70 * s, hy - 15 * s - math.sin(a) * 70 * s)], fill=255,
               width=max(1, int(4 * s)))
    # kanatlar (tüy tırtıklı)
    for side in (-1, 1):
        root = (cx + side * 20 * s, cy - 20 * s)
        tipx = cx + side * 500 * s
        tipy = cy - 420 * s * up
        pts = [root, (cx + side * 200 * s, cy - 230 * s * up - 40 * s), (tipx, tipy)]
        n = 9
        for i in range(n + 1):
            t = i / n
            bx = tipx + (cx + side * 40 * s - tipx) * t
            by = tipy + (cy + 30 * s - tipy) * t + math.sin(t * math.pi) * 120 * s
            pts.append((bx + side * 0 * s, by + (35 * s if i % 2 else 0) + 40 * s * (1 - t)))
        d.polygon(pts, fill=255)
    # kuyruk: uzun dalgalı tüyler
    for k in range(7):
        pts = []
        for i in range(40):
            t = i / 39
            x = cx - f * (70 + t * 620 * tail) * s
            y = cy + 10 * s + t * (60 + k * 22) * s + math.sin(t * 5 + k) * 30 * s
            pts.append((x, y))
        d.line(pts, fill=255, width=max(1, int((14 - k) * s * 1.2)), joint="curve")
        ex, ey = pts[-1]
        d.ellipse([ex - 14 * s, ey - 9 * s, ex + 14 * s, ey + 9 * s], fill=255)


def serpent(d, pts_fn, n, r0, r1, spikes=False):
    prev = None
    for i in range(n):
        t = i / (n - 1)
        x, y = pts_fn(t)
        r = r0 + (r1 - r0) * t
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        if spikes and i % 4 == 0 and prev:
            dx, dy = x - prev[0], y - prev[1]
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L, dx / L
            d.polygon([(x + nx * r * 0.6 - dx * 0.5, y + ny * r * 0.6 - dy * 0.5),
                       (x + nx * r * 1.9, y + ny * r * 1.9 - 0),
                       (x + nx * r * 0.6 + dx * 0.5, y + ny * r * 0.6 + dy * 0.5)], fill=255)
        prev = (x, y)


def golden_dots(img, pts, color=(255, 200, 80), r=6):
    arr = np.asarray(img).astype(np.float32)
    for (x, y) in pts:
        arr = glow(arr, x, y, r * 4, (color[0] * 0.5, color[1] * 0.5, color[2] * 0.3), 1.0)
    img = to_img(arr)
    d = ImageDraw.Draw(img)
    for (x, y) in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)
    return img


def rim(img, mask, color, offset=(-3, -3), blur=2, alpha=0.8):
    """Silüete arkadan vuran ışık kenarı."""
    shifted = Image.new("L", (W, H), 0)
    shifted.paste(mask, offset)
    edge = Image.fromarray(np.clip(np.asarray(mask, np.int16) - np.asarray(shifted, np.int16), 0, 255).astype(np.uint8))
    return paste_mask(img, edge, color, blur, alpha)


def silhouette(img, draw_fn, color, rim_color=None, blur=0, rim_off=(-3, -3)):
    m = layer()
    out = draw_fn(ImageDraw.Draw(m))
    img = paste_mask(img, m, color, blur)
    if rim_color:
        img = rim(img, m, rim_color, rim_off)
    return img, out, m


def apple_points(canopy, n, seed):
    rnd = random.Random(seed)
    pts = []
    for _ in range(n):
        cx, cy, r = rnd.choice(canopy)
        pts.append((cx + rnd.uniform(-r, r) * 0.8, cy + rnd.uniform(-r, r) * 0.8))
    return pts


# ---------------------------------------------------------------- sahneler
def s01():
    a = grad([(0, (40, 30, 70)), (0.45, (230, 120, 60)), (0.62, (255, 190, 110)), (1, (60, 40, 30))])
    a = glow(a, 640, 430, 260, (255, 170, 80), 0.9)
    a = rays(a, 640, 430, (255, 200, 120), strength=0.25)
    img = to_img(a)
    img = mountains(img, 11, 470, 60, (120, 70, 70), blur=3)
    img, _, _ = silhouette(img, lambda d: palace(d, 640, 520, 520), (55, 30, 35), (255, 180, 100))
    img, _, _ = silhouette(img, lambda d: [cypress(d, x, 600, h) for x, h in
                                            [(140, 330), (210, 270), (1080, 320), (1150, 280)]], (25, 20, 18))
    img = fog(img, 560, 50, (255, 190, 130), 0.35)
    m = layer()
    d = ImageDraw.Draw(m)
    d.rectangle([0, 600, W, H], fill=255)
    img = paste_grad_mask(img, m, [(0, (40, 25, 20)), (1, (15, 10, 8))])
    canopy = []
    img, canopy, _ = silhouette(img, lambda d: tree(d, 640, 640, 300, seed=7), (20, 25, 15), (255, 200, 120))
    img = golden_dots(img, apple_points(canopy, 28, 1), (255, 205, 70), 6)
    img, _, _ = silhouette(img, lambda d: [person(d, 470, 660, 150, crown=True, cape=True, bulk=1.25),
                                            person(d, 790, 660, 130), person(d, 850, 660, 125),
                                            person(d, 905, 660, 115)], (12, 9, 8), (255, 190, 110))
    return finish(img, (1.05, 1.0, 0.92), seed=1)


def s02():
    a = grad([(0, (5, 8, 25)), (0.6, (20, 35, 70)), (1, (5, 8, 15))])
    a = glow(a, 1000, 140, 120, (200, 220, 255), 1.0)
    img = stars(to_img(a), 300, 4)
    d = ImageDraw.Draw(img)
    d.ellipse([970, 110, 1030, 170], fill=(235, 240, 255))
    img = mountains(img, 21, 520, 40, (15, 22, 40), blur=2)
    img, _, _ = silhouette(img, lambda d: palace(d, 260, 560, 380), (10, 14, 28), (120, 150, 210))
    m = layer()
    ImageDraw.Draw(m).rectangle([0, 610, W, H], fill=255)
    img = paste_mask(img, m, (8, 10, 16))
    img, canopy, _ = silhouette(img, lambda d: tree(d, 560, 650, 300, seed=8), (8, 12, 18), (140, 170, 230))
    img = golden_dots(img, apple_points(canopy, 22, 2), (255, 200, 60), 6)
    img, _, _ = silhouette(img, lambda d: person(d, 860, 700, 520, turban=False, horns=True, bulk=1.7, lean=-1.2,
                                                 arm=[(-1, 1.0), (1, 0.1)]), (18, 22, 30), (150, 180, 240),
                           rim_off=(4, -3))
    img = fog(img, 640, 80, (60, 80, 120), 0.45)
    return finish(img, (0.9, 0.97, 1.1), seed=2)


def s03():
    a = grad([(0, (8, 6, 12)), (0.7, (30, 18, 15)), (1, (10, 6, 5))])
    a = glow(a, 420, 330, 260, (255, 120, 40), 1.0)
    img = stars(to_img(a), 120, 5, 0.4)
    m = layer()
    ImageDraw.Draw(m).rectangle([0, 600, W, H], fill=255)
    img = paste_mask(img, m, (20, 12, 8))
    img, canopy, _ = silhouette(img, lambda d: tree(d, 780, 640, 420, seed=9), (12, 10, 8), (255, 140, 60))
    img = golden_dots(img, apple_points(canopy, 30, 3), (255, 200, 70), 7)
    # meşale
    img, _, _ = silhouette(img, lambda d: d.line([(420, 640), (405, 420)], fill=255, width=10), (30, 20, 12))
    a = np.asarray(img).astype(np.float32)
    a = glow(a, 404, 400, 60, (255, 160, 60), 1.4)
    img = to_img(a)
    d = ImageDraw.Draw(img)
    d.polygon([(390, 418), (404, 360), (420, 418)], fill=(255, 210, 120))
    img, _, _ = silhouette(img, lambda d: person(d, 560, 665, 260, sword=(1, 1.35), arm=[(-1, -0.1), (1, 1.2)]),
                           (10, 8, 7), (255, 150, 70))
    return finish(img, (1.08, 0.98, 0.88), seed=3)


def s04():
    a = grad([(0, (6, 10, 25)), (0.6, (25, 30, 55)), (1, (6, 6, 10))])
    a = glow(a, 300, 120, 140, (180, 200, 255), 0.8)
    a = glow(a, 700, 420, 160, (255, 230, 190), 0.6)
    img = stars(to_img(a), 200, 6)
    m = layer()
    ImageDraw.Draw(m).rectangle([0, 620, W, H], fill=255)
    img = paste_mask(img, m, (8, 8, 12))
    img, canopy, _ = silhouette(img, lambda d: tree(d, 200, 650, 330, seed=10), (8, 10, 16))
    img = golden_dots(img, apple_points(canopy, 15, 4), (255, 200, 60), 5)
    img, _, _ = silhouette(img, lambda d: person(d, 920, 700, 500, turban=False, horns=True, bulk=1.7, lean=1.5,
                                                 arm=[(-1, -0.6), (1, 0.6)]), (20, 22, 30), (170, 190, 255),
                           rim_off=(-4, -2))
    img, _, _ = silhouette(img, lambda d: person(d, 560, 690, 270, sword=(1, 0.25), lean=1.5,
                                                 arm=[(-1, 0.9), (1, 0.2)]), (10, 8, 8), (255, 220, 170))
    # kılıç parıltısı yayı
    a = np.asarray(img).astype(np.float32)
    d2 = layer()
    ImageDraw.Draw(d2).arc([520, 380, 860, 640], 260, 360, fill=255, width=6)
    img = paste_mask(img, d2, (255, 240, 210), blur=4)
    img = paste_mask(img, d2, (255, 255, 255), blur=0, alpha=0.6)
    return finish(img, (0.95, 0.97, 1.05), seed=4)


def s05():
    a = grad([(0, (150, 160, 175)), (0.55, (210, 200, 190)), (1, (70, 65, 60))])
    a = glow(a, 1050, 420, 300, (255, 210, 160), 0.6)
    img = to_img(a)
    img = mountains(img, 31, 440, 90, (120, 120, 130), blur=4)
    img = mountains(img, 32, 520, 70, (85, 82, 88), blur=2)
    img = fog(img, 520, 60, (210, 205, 200), 0.55)
    m = layer()
    ImageDraw.Draw(m).polygon([(0, 590), (400, 570), (900, 585), (W, 575), (W, H), (0, H)], fill=255)
    img = paste_grad_mask(img, m, [(0, (60, 55, 50)), (1, (25, 22, 20))])
    # kan izi
    d = ImageDraw.Draw(img)
    rnd = random.Random(5)
    for i in range(26):
        t = i / 25
        x, y = 80 + t * 520, 700 - t * 80 + rnd.uniform(-6, 6)
        r = rnd.uniform(2, 5)
        d.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5], fill=(90, 10, 10))
    img, _, _ = silhouette(img, lambda d: well(d, 640, 640, 90), (45, 42, 40), (220, 210, 200))
    img, _, _ = silhouette(img, lambda d: [person(d, 500, 650, 200, arm=[(-1, 0.2), (1, -0.6)]),
                                            person(d, 780, 650, 205, arm=[(-1, -0.6), (1, 0.3)]),
                                            person(d, 880, 655, 215)], (25, 22, 22), (230, 220, 210))
    # ip kangalı
    d = ImageDraw.Draw(img)
    d.ellipse([915, 610, 965, 640], outline=(120, 95, 60), width=5)
    return finish(img, (0.98, 0.98, 1.0), grain=10, seed=5)


def s06():
    a = np.zeros((H, W, 3), np.float32) + 6
    a = glow(a, 640, 90, 150, (230, 240, 255), 2.2)
    a = rays(a, 640, 60, (200, 210, 230), n=6, strength=0.6, seed=6)
    img = to_img(a)
    # kuyu duvarları: perspektif taşlar
    d = ImageDraw.Draw(img)
    rnd = random.Random(6)
    for ring in range(18):
        t = ring / 17
        r = 110 + t ** 1.6 * 900
        b = int(70 * (1 - t) + 15)
        for k in range(24):
            a0 = k * 15 + (ring % 2) * 7.5
            d.arc([640 - r, 90 - r * 0.85, 640 + r, 90 + r * 0.85], a0, a0 + 13, fill=(b, b + 5, b - 5),
                  width=int(6 + t * 50))
    # yosun lekeleri
    for _ in range(300):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        if math.hypot(x - 640, (y - 90) / 0.85) > 140:
            r = rnd.uniform(2, 10)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(20, 40 + rnd.randint(0, 30), 18))
    d.ellipse([570, 30, 710, 150], fill=(240, 245, 255))
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    # ip ve şehzade
    img, _, _ = silhouette(img, lambda d: (d.line([(640, 90), (640, 420)], fill=255, width=5),
                                           person(d, 640, 640, 260, arm=[(-1, 1.45), (1, 1.45)])),
                           (12, 12, 12), (220, 230, 255), rim_off=(0, 3))
    a = np.asarray(img).astype(np.float32)
    for _ in range(140):  # toz zerreleri
        x, y = rnd.gauss(640, 120), rnd.uniform(100, 600)
        a = glow(a, x, y, 4, (180, 180, 170), 0.5) if rnd.random() < 0.15 else a
    return finish(to_img(a), (0.95, 1.0, 1.02), grain=11, seed=6)


def s07():
    a = grad([(0, (30, 15, 8)), (0.6, (70, 35, 15)), (1, (20, 10, 6))])
    for x in (180, 1100):
        a = glow(a, x, 260, 160, (255, 150, 60), 1.1)
    a = glow(a, 640, 400, 300, (200, 110, 50), 0.5)
    img = to_img(a)
    d = ImageDraw.Draw(img)
    # taş kemerler
    for cx in (320, 640, 960):
        d.rectangle([cx - 150, 80, cx + 150, 560], outline=(35, 18, 10), width=24)
        d.chord([cx - 150, -50, cx + 150, 250], 180, 360, fill=(35, 18, 10))
    # halı
    d.polygon([(260, 700), (420, 540), (860, 540), (1020, 700)], fill=(110, 20, 25))
    d.polygon([(300, 690), (440, 552), (840, 552), (980, 690)], outline=(200, 140, 50), width=4)
    for x in (180, 1100):
        d.polygon([(x - 10, 290), (x, 250), (x + 10, 290)], fill=(255, 220, 140))
        d.rectangle([x - 6, 290, x + 6, 330], fill=(120, 80, 30))
    img, _, _ = silhouette(img, lambda d: [person(d, x, 620, 190, turban=False, bulk=1.25,
                                                  arm=[(-1, -0.9), (1, -0.9)]) for x in (520, 640, 760)],
                           (35, 15, 25), (255, 170, 90))
    # kız başörtüleri / taçlar
    img, _, _ = silhouette(img, lambda d: [d.polygon([(x - 18, 450), (x, 420), (x + 18, 450), (x + 22, 520), (x - 22, 520)],
                                                     fill=255) for x in (520, 640, 760)], (60, 20, 40))
    img, _, _ = silhouette(img, lambda d: person(d, 1000, 610, 230, sword=(1, -0.6)), (12, 8, 6), (255, 200, 120),
                           rim_off=(3, -2))
    return finish(img, (1.08, 0.98, 0.9), seed=7)


def s08():
    a = grad([(0, (12, 6, 4)), (0.7, (55, 25, 10)), (1, (15, 8, 4))])
    a = glow(a, 640, 650, 420, (255, 110, 30), 1.0)
    img = to_img(a)
    rnd = random.Random(8)
    img = mountains(img, 41, 300, 150, (25, 12, 8), rough=0.7)  # mağara tavanı (ters)
    img = img.transpose(Image.FLIP_TOP_BOTTOM)
    a = np.asarray(img).astype(np.float32)
    a = glow(a, 640, 600, 380, (255, 120, 40), 0.7)
    img = to_img(a)
    m = layer()
    ImageDraw.Draw(m).rectangle([0, 630, W, H], fill=255)
    img = paste_mask(img, m, (20, 10, 6))
    img, _, _ = silhouette(img, lambda d: person(d, 840, 690, 560, turban=False, horns=True, bulk=1.8, lean=2.5,
                                                 arm=[(-1, 1.4), (1, -0.2)]), (25, 14, 10), (255, 140, 60),
                           rim_off=(-4, -2))
    img, _, _ = silhouette(img, lambda d: person(d, 430, 690, 280, sword=(1, 0.55), lean=1.2,
                                                 arm=[(-1, 0.6), (1, 0.4)]), (10, 6, 5), (255, 180, 90))
    a = np.asarray(img).astype(np.float32)
    for _ in range(160):  # kıvılcımlar
        x, y = rnd.uniform(200, 1100), rnd.uniform(150, 650)
        a = glow(a, x, y, rnd.uniform(2, 5), (255, 170, 60), rnd.uniform(0.5, 1.4))
    img = to_img(a)
    img = fog(img, 640, 60, (120, 70, 40), 0.35)
    return finish(img, (1.1, 0.95, 0.85), seed=8)


def s09():
    a = grad([(0, (110, 140, 180)), (0.55, (200, 190, 170)), (1, (80, 70, 60))])
    a = glow(a, 250, 120, 200, (255, 245, 220), 0.7)
    img = to_img(a)
    img = mountains(img, 51, 470, 100, (110, 115, 125), blur=4)
    img = fog(img, 480, 50, (200, 200, 200), 0.4)
    m = layer()
    ImageDraw.Draw(m).polygon([(0, 580), (W, 560), (W, H), (0, H)], fill=255)
    img = paste_grad_mask(img, m, [(0, (70, 62, 52)), (1, (30, 26, 22))])
    img, _, _ = silhouette(img, lambda d: well(d, 640, 650, 110), (50, 46, 42), (230, 220, 200))
    # kesilen ip: üst parça + düşen parça
    d = ImageDraw.Draw(img)
    d.line([(640, 420), (640, 470)], fill=(140, 110, 70), width=6)
    d.line([(640, 490), (632, 560)], fill=(140, 110, 70), width=6)
    img, _, _ = silhouette(img, lambda d: [person(d, 560, 640, 250, sword=(1, -0.3), lean=0.8,
                                                  arm=[(-1, 0.1), (1, 0.2)]),
                                           person(d, 740, 640, 255, lean=-0.6, arm=[(-1, 0.3), (1, -0.5)])],
                           (25, 20, 22), (240, 230, 210))
    img, _, _ = silhouette(img, lambda d: [person(d, x, 640, 170, turban=False, bulk=1.25,
                                                  arm=[(-1, 1.3), (1, 1.3)]) for x in (930, 1010, 1090)],
                           (60, 30, 45), (240, 220, 210))
    return finish(img, (1.0, 0.98, 0.96), seed=9)


def s10():
    a = grad([(0, (45, 40, 55)), (0.5, (85, 75, 85)), (1, (25, 22, 28))])
    a = glow(a, 900, 330, 260, (170, 150, 180), 0.5)
    img = to_img(a)
    img = mountains(img, 61, 380, 140, (60, 55, 70), blur=5, rough=0.62)
    img = mountains(img, 62, 470, 90, (45, 40, 52), blur=3, rough=0.62)
    img = fog(img, 470, 60, (120, 110, 125), 0.5)
    m = layer()
    ImageDraw.Draw(m).polygon([(0, 560), (W, 540), (W, H), (0, H)], fill=255)
    img = paste_grad_mask(img, m, [(0, (40, 35, 40)), (1, (15, 13, 15))])
    img, _, _ = silhouette(img, lambda d: [tree(d, x, y, h, seed=s, gnarled=True, spread=1.3)
                                           for x, y, h, s in [(150, 600, 380, 12), (1100, 590, 330, 13),
                                                              (960, 560, 180, 14)]], (18, 16, 20))
    # patika
    m = layer()
    ImageDraw.Draw(m).polygon([(560, H), (620, 560), (660, 560), (760, H)], fill=255)
    img = paste_mask(img, m, (70, 62, 60), blur=6, alpha=0.6)
    img, _, _ = silhouette(img, lambda d: person(d, 640, 650, 190, sword=(1, -1.2), cape=True,
                                                 arm=[(-1, -0.4), (1, -1.0)]), (12, 10, 12), (170, 160, 190))
    img = fog(img, 700, 60, (90, 80, 95), 0.3)
    return finish(img, (0.95, 0.95, 1.05), seed=10)


def s11():
    a = grad([(0, (60, 60, 65)), (0.5, (140, 125, 110)), (1, (40, 35, 30))])
    a = glow(a, 400, 300, 260, (255, 220, 170), 0.6)
    img = to_img(a)
    img = mountains(img, 71, 430, 110, (90, 85, 85), blur=3)
    m = layer()
    ImageDraw.Draw(m).polygon([(0, 580), (W, 560), (W, H), (0, H)], fill=255)
    img = paste_grad_mask(img, m, [(0, (70, 60, 50)), (1, (25, 22, 18))])
    # köy evleri
    img, _, _ = silhouette(img, lambda d: [(d.rectangle([x, 520, x + 70, 590], fill=255),
                                            d.polygon([(x - 8, 522), (x + 35, 490), (x + 78, 522)], fill=255))
                                           for x in (40, 130, 220)], (50, 42, 38), blur=1)
    # ejderha
    def path(t):
        return (1240 - t * 700 + math.sin(t * 9) * 60, 610 - math.sin(t * math.pi) * 260 - t * 60)
    img, _, _ = silhouette(img, lambda d: (serpent(d, path, 220, 70, 18, spikes=True),
                                           d.polygon([(540, 300), (420, 250), (440, 330), (520, 360)], fill=255),
                                           d.polygon([(540, 300), (600, 210), (585, 300)], fill=255)),
                           (28, 32, 26), (200, 230, 180), rim_off=(-3, -3))
    a = np.asarray(img).astype(np.float32)
    a = glow(a, 450, 285, 25, (255, 160, 60), 1.5)  # göz / ateş
    img = to_img(a)
    img, _, _ = silhouette(img, lambda d: person(d, 340, 660, 230, sword=(1, 0.9), lean=1.0,
                                                 arm=[(-1, 0.3), (1, 0.9)]), (12, 10, 9), (255, 230, 190))
    img, _, _ = silhouette(img, lambda d: [person(d, x, 600, 90, turban=False) for x in (90, 150, 200)],
                           (35, 30, 28), blur=1)
    # kaynak suyu
    m = layer()
    ImageDraw.Draw(m).ellipse([900, 640, 1250, 700], fill=255)
    img = paste_mask(img, m, (120, 150, 170), blur=3, alpha=0.7)
    return finish(img, (1.0, 1.0, 0.96), seed=11)


def s12():
    a = grad([(0, (30, 50, 30)), (0.5, (90, 120, 70)), (1, (15, 25, 12))])
    a = rays(a, 800, -50, (255, 240, 180), n=10, strength=0.6, seed=12)
    img = to_img(a)
    img, _, _ = silhouette(img, lambda d: [tree(d, x, 720, h, seed=s) for x, h, s in
                                           [(80, 600, 20), (1220, 650, 21)]], (25, 40, 22), blur=4)
    # dev çınar gövdesi
    img, _, _ = silhouette(img, lambda d: (d.polygon([(700, H), (760, 0), (980, 0), (1040, H)], fill=255),
                                           d.ellipse([560, 80, 1200, 230], fill=255)),
                           (40, 32, 22), (180, 200, 130), rim_off=(-4, 0))
    # yuva ve yavrular
    img, _, _ = silhouette(img, lambda d: d.chord([660, 110, 1080, 240], 0, 180, fill=255), (70, 55, 30))
    for x in (760, 860, 960):
        m = layer()
        ImageDraw.Draw(m).ellipse([x - 32, 120, x + 32, 180], fill=255)
        img = paste_mask(img, m, (60, 170, 110))
        img = rim(img, m, (220, 255, 200))
    # yılan
    def path(t):
        return (870 + math.sin(t * 14) * 70, 700 - t * 470)
    img, _, _ = silhouette(img, lambda d: (serpent(d, path, 260, 26, 16),
                                           d.ellipse([845, 210, 905, 250], fill=255)),
                           (10, 10, 8), (160, 200, 120))
    img, _, _ = silhouette(img, lambda d: person(d, 420, 700, 270, sword=(1, 0.7), lean=1.4,
                                                 arm=[(-1, 0.6), (1, 0.8)]), (15, 18, 10), (230, 240, 180))
    return finish(img, (0.98, 1.04, 0.95), seed=12)


def s13():
    a = grad([(0, (70, 110, 120)), (0.5, (230, 200, 130)), (1, (60, 50, 30))])
    a = glow(a, 640, 280, 320, (255, 230, 160), 1.0)
    a = rays(a, 640, 280, (255, 230, 170), n=16, strength=0.4, seed=13)
    img = to_img(a)
    img = mountains(img, 81, 560, 60, (110, 100, 70), blur=4)
    m = layer()
    ImageDraw.Draw(m).rectangle([0, 640, W, H], fill=255)
    img = paste_mask(img, m, (35, 30, 18))
    # kuş: zümrüt-altın degrade dolgu
    m = layer()
    bird(ImageDraw.Draw(m), 640, 330, 1150, up=0.75, facing=1, tail=0.8)
    img = paste_grad_mask(img, m, [(0, (40, 160, 110)), (0.45, (20, 110, 80)), (0.75, (180, 150, 50)),
                                   (1, (90, 70, 20))])
    img = rim(img, m, (255, 240, 170), offset=(0, 4), blur=3, alpha=1.0)
    a = np.asarray(img).astype(np.float32)
    a = glow(a, 815, 215, 14, (255, 230, 140), 1.6)
    img = to_img(a)
    img, _, _ = silhouette(img, lambda d: person(d, 640, 690, 110, arm=[(-1, 0.9), (1, 0.9)]), (15, 12, 8),
                           (255, 230, 170))
    return finish(img, (1.04, 1.0, 0.92), seed=13)


def s14():
    a = grad([(0, (8, 10, 20)), (0.4, (40, 60, 100)), (0.75, (255, 220, 160)), (1, (255, 250, 230))])
    a = glow(a, 1100, 80, 300, (255, 240, 200), 1.0)
    img = to_img(a)
    # bulut katmanları
    rnd = random.Random(14)
    for k, (y, col, bl) in enumerate([(560, (210, 200, 190), 10), (640, (240, 230, 215), 6)]):
        m = layer()
        d = ImageDraw.Draw(m)
        for _ in range(60):
            x = rnd.uniform(-50, W + 50)
            r = rnd.uniform(40, 120)
            d.ellipse([x - r * 1.6, y - r * 0.6 + rnd.uniform(-30, 30), x + r * 1.6, y + r], fill=255)
        img = paste_mask(img, m, col, blur=bl)
    m = layer()
    bird(ImageDraw.Draw(m), 600, 330, 900, up=0.35, facing=1, tail=1.1)
    img = paste_grad_mask(img, m, [(0, (30, 150, 100)), (0.4, (15, 100, 70)), (0.7, (170, 140, 45)),
                                   (1, (110, 90, 30))])
    img = rim(img, m, (255, 240, 190), offset=(-5, 4), blur=3, alpha=1.0)
    # sırtta şehzade + tulumlar
    img, _, _ = silhouette(img, lambda d: (person(d, 590, 300, 95, arm=[(-1, 0.2), (1, 0.6)]),
                                           d.ellipse([520, 270, 555, 305], fill=255),
                                           d.ellipse([620, 275, 652, 305], fill=255)), (20, 14, 10),
                           (255, 230, 170))
    return finish(img, (1.0, 1.0, 1.0), seed=14)


def s15():
    a = grad([(0, (40, 60, 110)), (0.45, (250, 170, 110)), (0.62, (255, 225, 170)), (1, (230, 180, 120))])
    a = glow(a, 300, 470, 260, (255, 220, 150), 1.0)
    a = rays(a, 300, 470, (255, 230, 170), n=18, strength=0.35, seed=15)
    img = to_img(a)
    # Kaf Dağı: tek dev zirve, karlı
    m = layer()
    pts = ridge(91, 640, 30)
    pts = [(x, min(y, 640 - 560 * max(0, 1 - abs(x - 760) / 520) ** 1.15)) for x, y in pts]
    ImageDraw.Draw(m).polygon(pts + [(W, H), (0, H)], fill=255)
    img = paste_grad_mask(img, m, [(0, (240, 235, 240)), (0.35, (170, 150, 170)), (0.7, (90, 70, 80)),
                                   (1, (50, 40, 45))])
    img = rim(img, m, (255, 230, 190), offset=(4, 3), blur=2, alpha=1.0)
    # bulut denizi
    rnd = random.Random(15)
    m = layer()
    d = ImageDraw.Draw(m)
    for _ in range(80):
        x = rnd.uniform(-50, W + 50)
        r = rnd.uniform(40, 110)
        d.ellipse([x - r * 1.8, 600 - r * 0.5 + rnd.uniform(-25, 25), x + r * 1.8, 640 + r], fill=255)
    img = paste_mask(img, m, (255, 225, 185), blur=8)
    # zirvede kuş ve şehzade
    m = layer()
    bird(ImageDraw.Draw(m), 830, 210, 480, up=0.9, facing=-1, tail=0.7)
    img = paste_grad_mask(img, m, [(0, (40, 170, 110)), (0.3, (20, 110, 80)), (0.55, (190, 160, 60)),
                                   (1, (110, 90, 30))])
    img = rim(img, m, (255, 240, 190), offset=(3, 3), blur=2, alpha=1.0)
    img, _, _ = silhouette(img, lambda d: person(d, 700, 150, 85, arm=[(-1, 1.2), (1, 0.4)]), (25, 18, 15),
                           (255, 230, 180))
    a = np.asarray(img).astype(np.float32)
    a = glow(a, 735, 120, 30, (180, 255, 200), 1.5)  # iyileştiren tüyün ışığı
    return finish(to_img(a), (1.03, 1.0, 0.95), seed=15)


SCENES = [
    (s01, "Saray Bahçesi",
     "Bir varmış bir yokmuş... Padişahın bahçesinde her yıl altın elmalar veren sihirli bir ağaç varmış."),
    (s02, "Gece Gelen Dev",
     "Ama elmalar her olgunlaştığında karanlıktan bir dev çıkar, hepsini çalıp götürürmüş."),
    (s03, "Küçük Şehzadenin Nöbeti",
     "Ağabeyleri uyuyakalınca sıra küçük şehzadeye gelmiş. Parmağını kesip tuz basmış, sabaha dek uyumamış."),
    (s04, "Kılıç Darbesi",
     "Dev ağaca uzanınca şehzade kılıcını savurmuş. Yaralanan dev kan izi bırakarak kaçmış."),
    (s05, "Kuyunun Başında",
     "Üç kardeş kan izini sürerek ıssız bir yerde, dibi görünmeyen derin bir kuyuya varmışlar."),
    (s06, "Kuyuya İniş",
     "Ağabeyler korkmuş. Belini iple bağlayan küçük şehzade karanlık kuyuya inmiş."),
    (s07, "Tutsak Kız Kardeşler",
     "Kuyunun dibindeki yeraltı sarayında, devin tutsak ettiği üç güzel kız kardeşi bulmuş."),
    (s08, "Devle Savaş",
     "Uyanan devle kıyasıya dövüşmüş ve onu tek kılıç darbesiyle yere sermiş."),
    (s09, "İhanet",
     "Şehzade kızları yukarı çıkarmış. Sıra kendisine gelince kıskanç ağabeyleri ipi kesip onu kuyuda bırakmış."),
    (s10, "Karanlık Diyar",
     "Şehzade yerin altındaki karanlık diyarda, yönünü bilmeden günlerce yol yürümüş."),
    (s11, "Suyu Kesen Ejderha",
     "Halkın suyunu kesen ejderhayı öldürmüş. Padişahları ona dilediğini sormuş: \"Beni yeryüzüne çıkarın.\""),
    (s12, "Yavruları Kurtarmak",
     "Bir çınarın altında dinlenirken, Zümrüdüanka'nın yavrularına tırmanan dev yılanı görüp öldürmüş."),
    (s13, "Zümrüdüanka",
     "Yuvasına dönen Zümrüdüanka iyiliği görmüş: \"Kırk batman et, kırk tulum su hazırla; seni yeryüzüne çıkarayım.\""),
    (s14, "Göğe Yükseliş",
     "Zümrüdüanka \"Gak\" dedikçe et, \"Guk\" dedikçe su vermiş. Et bitince şehzade kendi bacağından kesip vermiş."),
    (s15, "Kaf Dağı",
     "Kaf Dağı'nın tepesine varınca Zümrüdüanka bu fedakârlığı anlamış, sakladığı eti yerine koyup bacağını iyileştirmiş."),
]


# ---------------------------------------------------------------- film şeridi
def wrap(text, font, maxw, d):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def filmstrip(frame, idx, title, caption):
    fw, fh = 1200, 675
    frame = frame.resize((fw, fh), Image.LANCZOS)
    side, top, cap_h = 95, 46, 170
    Wt, Ht = fw + 2 * side, top + fh + cap_h
    film = (18, 15, 13)
    img = Image.new("RGB", (Wt, Ht), film)
    d = ImageDraw.Draw(img)
    # perforasyon delikleri (iki kenar)
    hole_w, hole_h, pitch = 46, 30, 52
    for x0 in (24, Wt - 24 - hole_w):
        y = 10
        while y + hole_h < Ht:
            d.rounded_rectangle([x0, y, x0 + hole_w, y + hole_h], radius=6, fill=(236, 230, 215))
            y += pitch
    # kenar yazıları (film stoğu işaretleri)
    mono = ImageFont.truetype(MONO, 15)
    edge = Image.new("RGBA", (Ht, 22), (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge)
    ed.text((40, 2), f"ZÜMRÜDÜANKA 35mm  ▸ {idx:02d}  ▸ KAF DAĞI MASALI  ▸ {idx:02d}A", font=mono,
            fill=(230, 150, 50, 220))
    img.paste(edge.rotate(90, expand=True), (Wt - side + 2, 0), edge.rotate(90, expand=True))
    img.paste(edge.rotate(270, expand=True), (side - 24, 0), edge.rotate(270, expand=True))
    # üst kare numarası
    d.text((side, 12), f"{idx:02d}", font=ImageFont.truetype(MONO, 22), fill=(230, 150, 50))
    d.text((side + 50, 14), title.upper(), font=ImageFont.truetype(SERIF_B, 18), fill=(225, 215, 195))
    # kare + ince kenar
    img.paste(frame, (side, top))
    d.rectangle([side - 2, top - 2, side + fw + 1, top + fh + 1], outline=(50, 45, 40), width=2)
    # altyazı
    font = ImageFont.truetype(SERIF, 26)
    lines = wrap(caption, font, fw - 60, d)
    lh = 38
    y = top + fh + (cap_h - lh * len(lines)) // 2
    for ln in lines:
        tw = d.textlength(ln, font=font)
        d.text(((Wt - tw) / 2, y), ln, font=font, fill=(245, 238, 220))
        y += lh
    return img


def main():
    os.makedirs(os.path.join(OUT, "kareler"), exist_ok=True)
    strips = []
    for i, (fn, title, cap) in enumerate(SCENES, 1):
        frame = fn()
        strip = filmstrip(frame, i, title, cap)
        path = os.path.join(OUT, "kareler", f"kare_{i:02d}.png")
        strip.save(path, optimize=True)
        strips.append(strip)
        print("kaydedildi:", path)
    # tüm kareler: 3 sütunlu kontak baskı
    sw, sh = strips[0].size
    sc = 0.5
    tw, th = int(sw * sc), int(sh * sc)
    cols, gap = 3, 0
    rows = math.ceil(len(strips) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * th), (18, 15, 13))
    for i, s in enumerate(strips):
        sheet.paste(s.resize((tw, th), Image.LANCZOS), ((i % cols) * tw, (i // cols) * th))
    sheet.save(os.path.join(OUT, "tum_kareler.jpg"), quality=90)
    print("kontak baskı kaydedildi")


if __name__ == "__main__":
    main()
