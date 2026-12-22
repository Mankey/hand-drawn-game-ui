# brushes.py - paints brush strokes, ink splats, printed dots and paper as PNGs (black or white with alpha, coloured later in the page).
# python brushes.py <out_dir> [--seed 0]     another seed = another hand
import argparse
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--seed', type=int, default=0)
o = ap.parse_args()
os.makedirs(o.out, exist_ok=True)


def noise(h, w, cy, cx, rn):
    g = (rn.rand(int(h / cy) + 4, int(w / cx) + 4) * 255).astype(np.uint8)
    im = Image.fromarray(g).resize((int(g.shape[1] * cx), int(g.shape[0] * cy)), Image.BICUBIC)
    return np.asarray(im, np.float32)[:h, :w] / 127.5 - 1


def save(a, n, color=(0, 0, 0), shrink=2):
    b = np.zeros(a.shape + (4,), np.uint8)
    b[..., :3] = color
    b[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray(b)
    im.resize((im.width // shrink, im.height // shrink), Image.LANCZOS).save(os.path.join(o.out, n + '.png'), optimize=True)


def stroke(n, w, h, seed, dry=.55, bow=.06, tip=.10):
    """one brush pull from left to right: wet at the start, dry and frayed at the end"""
    rn = np.random.RandomState(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / w
    mid = .5 + bow * np.sin(u * 2.6 + rn.rand() * 2) + .012 * noise(h, w, h, w / 6, rn)
    half = .36 * (1 + .10 * noise(h, w, h, w / 9, rn)) * np.clip(u / tip, 0, 1) ** .45 * np.clip((1 - u) / .05, 0, 1) ** .3
    v = (y / h - mid) / np.maximum(half, 1e-3)
    bristle = noise(h, w, h / 70, w / 3.2, rn) * .6 + noise(h, w, h / 150, w / 7, rn) * .5
    border = .97 + .09 * noise(h, w, h / 60, w / 14, rn) + .05 * noise(h, w, 5, 5, rn)
    form = np.clip((border - np.abs(v)) * h * .16, 0, 1)
    load = 1.35 - u * (.75 + dry) - .35 * np.abs(v) ** 3 * u
    save(form * np.clip((load + bristle * (.35 + .75 * u)) * 3.2, 0, 1), n)


def splat(n, g, seed, count=70, core=.17):
    rn = np.random.RandomState(seed)
    im = Image.new('L', (g, g), 0)
    d = ImageDraw.Draw(im)
    c, m = g / 2, 90
    a, z = np.linspace(0, 2 * np.pi, m, endpoint=False), np.ones(m)
    for _ in range(13):                        # spikes of different length, never regular
        i, L = rn.randint(m), rn.uniform(.25, 1.7)
        for k in (-1, 0, 1):
            z[(i + k) % m] += L * (1 if k == 0 else .32)
    z += rn.uniform(-.08, .08, m)
    d.polygon([(c + np.cos(p) * core * g * q, c + np.sin(p) * core * g * q) for p, q in zip(a, z)], fill=255)
    for _ in range(count):
        p, r = rn.rand() * 6.28, core * g * (1.05 + abs(rn.normal(0, .75)))
        s = max(1.5, g * .021 * abs(rn.normal(0, 1)) * (core * g * 1.6 / r))
        x, y = c + np.cos(p) * r, c + np.sin(p) * r
        d.ellipse([x - s, y - s, x + s, y + s], fill=255)
        if rn.rand() < .35:
            d.polygon([(x - np.sin(p) * s * .8, y + np.cos(p) * s * .8), (x + np.sin(p) * s * .8, y - np.cos(p) * s * .8), (x - np.cos(p) * s * 6, y - np.sin(p) * s * 6)], fill=255)
    b = np.asarray(im.filter(ImageFilter.GaussianBlur(g / 160)), np.float32) / 255
    save(np.clip((b + .10 * noise(g, g, g / 60, g / 60, rn) - .42) * 9, 0, 1), n)


def dots(n, w, h, p, side, seed):
    """printed dots that fade out (upwards, or to the left with side=1) with an uneven border"""
    rn = np.random.RandomState(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a, b = (x + y) / (1.414 * p), (x - y) / (1.414 * p)
    r = np.hypot(a - np.round(a), b - np.round(b))
    k = np.clip(((x / w if side else y / h) - .12) / .88 + .16 * noise(h, w, h / 3, w / 4, rn), 0, 1)
    save(np.clip((.60 * k - r) * p * .55, 0, 1) * (k > .03), n)


def wash(n, w, h, seed):
    """broad pale strokes, so a plain colour looks painted"""
    rn = np.random.RandomState(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    i = np.clip(y + x * .22 + 26 * noise(h, w, h / 3, w / 3, rn), 0, h * 1.4 - 1).astype(int)
    j, H = np.arange(w)[None].repeat(h, 0), int(h * 1.4) + 1
    save((noise(H, w, 5, w / 2.2, rn)[i, j] * .6 + noise(H, w, 34, w / 2.5, rn)[i, j] * .8) * .9 - .18, n, (255, 255, 255))


def paper(n, g, seed):
    a = np.random.RandomState(seed).normal(0, 1, (g, g)).astype(np.float32)
    f = np.asarray(Image.fromarray((a * 30 + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255 - .5
    save(np.clip(np.abs(f) * 1.5 - .02, 0, .5), n, (40, 20, 10), 1)


S = o.seed * 1000
for i in range(4):
    stroke(f'stroke_{i}', 1500, 360, S + 20 + i, dry=.35 + .14 * i)
for i in range(3):
    stroke(f'bar_{i}', 1300, 300, S + 60 + i, dry=-.35, bow=.02, tip=.03)
    splat(f'splat_{i}', 1000, S + 40 + i)
    wash(f'wash_{i}', 1000, 640, S + 80 + i)
dots('dots', 1400, 900, 17, 0, S + 1)
dots('dots_side', 1400, 900, 17, 1, S + 3)
paper('paper', 512, S + 5)
print('brushes:', len(os.listdir(o.out)), 'files in', o.out)
