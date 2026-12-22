# ink.py - turns raw data from blender/render.py (or a cut-out PNG) into a hand-inked, hand-coloured drawing.
# python ink.py <raw_dir> <art_dir> <name,name|all> [--style manga] [--versions 3] [--weight 1.0] [--scale 0.5]
# python ink.py --image cutout.png <art_dir> <name> [...]      transparent PNG in, inked drawing out (weaker than the 3D way)
# Writes <art_dir>/<name>_0.png, _1, _2: the same drawing three times with slightly different lines. Swapped 8x a second they "boil" like a cartoon.
import argparse
import os
import time
import numpy as np
from PIL import Image

# line: brush weight | hatch, dots: 0..1 strength | dot: dot size | slip: how far colour misses the line | sat, shade: colour and shadow tint
# edge: hardness of the shadow border | paint: visible brushwork | shine: white strokes | black: solid blacks
# dotshade: shadows are printed as dots instead of a solid tone
STYLES = dict(
    manga=dict(line=1.0, hatch=.62, dots=.42, dot=8.2, slip=1.0, sat=1.22, shade=(.56, .46, .66), edge=16, paint=1.0, shine=.55, black=.8, rough=.30),
    newsprint=dict(line=.8, hatch=0, dots=1, dot=15, dotshade=1, slip=3.4, sat=1.0, shade=(.45, .34, .50), edge=22, paint=.35, shine=0, black=.6, rough=.22),
    brush=dict(line=1.55, hatch=0, dots=0, dot=8, slip=1.6, sat=1.12, shade=(.40, .34, .52), edge=26, paint=1.7, shine=.8, black=1.0, rough=.62),
    crayon=dict(line=.75, hatch=.45, dots=0, dot=8, slip=1.4, sat=1.02, shade=(.72, .60, .72), edge=5, paint=2.6, shine=.15, black=.35, rough=.95),
    cel=dict(line=.95, hatch=0, dots=0, dot=8, slip=0, sat=1.18, shade=(.66, .58, .80), edge=40, paint=.12, shine=.9, black=0, rough=.04),
)
INK = np.array([20, 14, 24], np.float32)


def blur(a, r):
    """three box filters = soft blur, fast, no scipy"""
    r = max(1, int(round(r * .6)))
    k = 2 * r + 1
    a = a.astype(np.float32)
    for _ in range(3):
        for _ in range(2):
            c = np.cumsum(np.pad(a, ((0, 0), (r + 1, r)), 'edge'), 1, dtype=np.float32)
            a = np.ascontiguousarray(((c[:, k:] - c[:, :-k]) / k).T)
    return a


def noise(h, w, cell, rn):
    """soft noise -1..1, cell = size in pixels"""
    cell = max(1.0, cell)
    g = rn.rand(int(h / cell) + 4, int(w / cell) + 4).astype(np.float32)
    im = Image.fromarray(g).resize((int(g.shape[1] * cell), int(g.shape[0] * cell)), Image.BICUBIC)
    return np.asarray(im)[:h, :w] * 2 - 1


def shift(a, dx, dy):
    """read the picture at bent positions"""
    h, w = a.shape[:2]
    y, x = np.ogrid[0:h, 0:w]
    i = np.clip(np.rint(y + dy), 0, h - 1).astype(np.int32) * w + np.clip(np.rint(x + dx), 0, w - 1).astype(np.int32)
    return np.take(a.reshape((h * w,) + a.shape[2:]), i, 0)


def edges(a, s=1):
    r = np.zeros(a.shape, np.float32)
    q = np.abs(a[:, s:] - a[:, :-s])
    r[:, s:] = np.maximum(r[:, s:], q)
    r[:, :-s] = np.maximum(r[:, :-s], q)
    q = np.abs(a[s:] - a[:-s])
    r[s:] = np.maximum(r[s:], q)
    r[:-s] = np.maximum(r[:-s], q)
    return r


def ink(d, nr, st, weight=1.0, unit=1.0, seed=11, flat=False):
    F, A, G, L = d['color'].astype(np.float32), d['alpha'], d['form'], d['light'].astype(np.float32)
    h, w = A.shape
    e = unit
    rn = np.random.RandomState(seed)                       # stays the same: the character of the drawing
    rz = np.random.RandomState(seed + 100 * (nr + 1))      # new for each version: the boiling line
    bend = lambda z, amp: noise(h, w, z * e, rn) * amp * e + noise(h, w, z * .8 * e, rz) * amp * .42 * e
    dx, dy = bend(46, 2.6), bend(46, 2.6)
    A2, G2, F2 = shift(A, dx, dy), shift(G, dx, dy), shift(F, dx, dy)
    # --- where a pen would draw: outline, depth steps, creases, colour borders
    outer = edges(A2.astype(np.float32)) > .5
    depth = (edges(np.log(np.maximum(np.where(A2, G2[..., 2], 1e3), .01))) > .035) & A2 & ~outer
    crease = ((edges(G2[..., 0], 2) + edges(G2[..., 1], 2)) > .20) & A2
    cborder = (np.stack([edges(F2[..., i]) for i in range(3)]).max(0) > (26 if flat else 14)) & A2
    # --- pen pressure: wavers, fatter in the shade and low down
    li = blur(shift(L, dx, dy), 14 * e)
    press = 1 + .45 * noise(h, w, 60 * e, rn) + .16 * noise(h, w, 26 * e, rz) + .55 * (1 - np.clip(li * 1.6, 0, 1))
    rough = 1 + st['rough'] * noise(h, w, 2.6 * e, rn)
    fine = np.zeros((h, w), bool)                          # faces get the thin pen
    for c in d.get('fine', ()):
        fine |= (np.abs(F2 - c.astype(np.float32)).max(-1) < 3) & A2
    press = press * (1 - .55 * np.clip(blur(fine, 5 * e) * 3, 0, 1))
    face = np.abs(F2 - np.asarray(d['face'], np.float32)).max(-1) < 1.5 if 'face' in d else np.zeros((h, w), bool)
    face |= blur(face, 5 * e) * A2 > .25                   # face with eyes and mouth: never hatched, never lost in a hat's shadow

    def stroke(m, r):
        r = r * e * weight * st['line']
        return np.clip((blur(m, r) * r * 2.2 * press * rough - .42) * 3.0, 0, 1)
    pen = np.maximum.reduce([stroke(outer, 5.4), stroke(depth, 3.3), stroke(crease, 1.45), stroke(cborder, 1.2 if flat else 1.9)])
    # --- colour, slightly off register like cheap print
    k = st['slip']
    vx, vy = (noise(h, w, 70 * e, rn) * 2.2 * e + 2.6 * e) * k, (noise(h, w, 70 * e, rn) * 2.2 * e - 1.8 * e) * k
    Fc, Lc, Ac = shift(F, vx, vy), shift(L, dx, dy), shift(A, vx, vy)
    lw = blur(Lc, 2.2 * e) + .07 * noise(h, w, 9 * e, rn) + .05 * noise(h, w, 30 * e, rz)
    lit = np.clip((lw - .30) * st['edge'], 0, 1)[..., None]
    lit = np.where(fine[..., None], 1, np.where(face[..., None], np.maximum(lit, .55), lit))
    c = Fc / 255
    g = c.mean(-1, keepdims=True)
    dark = np.clip(np.clip(g + (c - g) * st['sat'], 0, 1) * np.array(st['shade'], np.float32) + np.array([.02, 0, .06], np.float32), 0, 1) * 255
    blot = (noise(h, w, 90 * e, rn) * .5 + noise(h, w, 24 * e, rn) * .3 + noise(h, w, 4 * e, rn) * .2)[..., None] * st['paint']
    c = np.clip(g + (c - g) * (1 + (st['sat'] - 1) * .4), 0, 1) * 255
    light = c * (1.04 + .07 * blot) + 8 * blot
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    if st['dots']:                                         # printed dots between light and shade
        p = st['dot'] * e
        u, v = (x * .866 + y * .5) / p, (-x * .5 + y * .866) / p
        r = np.hypot(u - np.round(u), v - np.round(v))
        t = np.clip((lw - .30) / .34, 0, 1)
        q = (np.clip((.50 * (1 - t) - r) * 9, 0, 1) * (t < 1) * st['dots'])[..., None]
        light = light * (1 - q) + dark * q
    deep_tone = dark * (1 + .10 * blot)
    if st.get('dotshade'):
        q = np.clip((.47 - r) * 9, 0, 1)[..., None]
        deep_tone = light * (1 - q) + deep_tone * q
    C = deep_tone * (1 - lit) + light * lit
    black = (Fc.mean(-1) < 60) & ~face
    if st['hatch']:                                        # pen hatching only in deep shade, strokes start and stop
        s = (x * .52 + y * .85 + 5 * e * noise(h, w, 70 * e, rn) + 1.2 * e * noise(h, w, 40 * e, rz)) / (9.5 * e)
        long = noise(h, w, 34 * e, rn)
        deep = np.clip((.16 - blur(Lc, 7 * e)) * 7, 0, 1) * (long > -.25) * ~face
        z = (np.clip((.17 * deep * (1 + .4 * long) - np.abs(s - np.round(s))) * 11, 0, 1) * ~black * st['hatch'])[..., None]
        C = C * (1 - z) + INK * z
    z = (np.clip((.10 - blur(Lc, 4 * e) - .05 * noise(h, w, 12 * e, rn)) * 14, 0, 1) * black * st['black'])[..., None]
    C = C * (1 - z) + INK * z
    if not flat:                                           # white gouache strokes where the light hits hardest
        nx, ny = G2[..., 0] * 2 - 1, G2[..., 1] * 2 - 1
        z = np.clip(((-nx * .62 + ny * .78) - .80 - .10 * noise(h, w, 20 * e, rn)) * 9, 0, 1) * (lw > .55) * A2
        z = (z * (blur(outer | depth, 6 * e) * 8 * e < .5) * st['shine'])[..., None]
        C = C * (1 - z) + 255 * z
    cover = (Ac & A2)[..., None]                           # where colour misses the line, paper shows
    C = np.where(cover, C, np.array([252, 246, 232], np.float32))
    C = C * (1 - pen[..., None]) + INK * pen[..., None]
    a = np.clip(np.maximum(blur(A2, .8), pen), 0, 1)
    return np.dstack([np.clip(C, 0, 255), a * 255]).astype(np.uint8)


def from_image(path, side=1000):
    """raw data guessed from a flat picture with transparent background"""
    im = Image.open(path).convert('RGBA')
    if im.getchannel('A').getextrema()[0] > 250:
        raise SystemExit('This picture has no transparent background. Cut the figure out first.')
    m = int(max(im.size) * .06)
    big = Image.new('RGBA', (im.width + 2 * m, im.height + 2 * m), (0, 0, 0, 0))
    big.paste(im, (m, m))
    k = side / big.height
    big = big.resize((int(big.width * k), side), Image.LANCZOS)
    a = np.asarray(big).astype(np.float32)
    al, c = a[..., 3] > 128, a[..., :3]
    lum = c @ np.array([.3, .59, .11], np.float32)
    # split the picture into paint (posterised, smooth) and light (how bright compared to its surroundings)
    flat = np.asarray(Image.fromarray(c.astype(np.uint8)).quantize(14, method=Image.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB').resize((big.width // 3, side // 3), Image.BILINEAR).resize(big.size, Image.BILINEAR)).astype(np.float32)
    w = blur(al, 26) + 1e-3
    local = blur(lum * al, 26) / w
    light = np.clip(.52 + (blur(lum, 2) - local) / 70, 0, 1)
    flat = np.clip(flat * 1.12, 0, 255)
    form = np.dstack([np.full(al.shape, .5), np.full(al.shape, .5), np.full(al.shape, 5.0)]).astype(np.float32)
    return dict(color=flat.astype(np.uint8), alpha=al, form=form, light=light, fine=np.zeros((0, 3), np.uint8))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--image')
    ap.add_argument('--style', default='manga', choices=list(STYLES))
    ap.add_argument('--versions', type=int, default=3)
    ap.add_argument('--weight', type=float, default=1.0, help='line weight; 1.6-2.2 for icons that are shown small')
    ap.add_argument('--ink', default='#140e18', help='line colour, a very dark tone of your palette')
    ap.add_argument('--scale', type=float, default=.5, help='final size compared to the raw render')
    o = ap.parse_args()
    INK[:] = [int(o.ink.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    if o.image:
        art, names, src = o.paths[0], [o.paths[1]], None
    else:
        src, art, names = o.paths[0], o.paths[1], o.paths[2]
        names = sorted(f[:-4] for f in os.listdir(src) if f.endswith('.npz')) if names == 'all' else names.split(',')
    os.makedirs(art, exist_ok=True)
    for n in names:
        t = time.time()
        if o.image:
            d = from_image(o.image)
        else:
            z = np.load(os.path.join(src, n + '.npz'))
            d = {k: z[k] for k in z.files}
        fine, face = d.pop('fine', ()), d.pop('face', None)
        H, B = d['alpha'].shape
        ys, xs = np.where(d['alpha'].any(1))[0], np.where(d['alpha'].any(0))[0]      # only work where something is drawn
        r = int(H * .02)
        y0, y1, x0, x1 = max(0, ys[0] - r), min(H, ys[-1] + r), max(0, xs[0] - r), min(B, xs[-1] + r)
        d = {k: v[y0:y1, x0:x1] for k, v in d.items()}
        d['fine'] = fine
        if face is not None:
            d['face'] = face
        for i in range(o.versions):
            full = np.zeros((H, B, 4), np.uint8)
            full[y0:y1, x0:x1] = ink(d, i, STYLES[o.style], o.weight, H / 1000, flat=bool(o.image))
            im = Image.fromarray(full)
            im.resize((round(B * o.scale), round(H * o.scale)), Image.LANCZOS).save(os.path.join(art, f'{n}_{i}.png'))
        print('INK', n, (round(B * o.scale), round(H * o.scale)), round(time.time() - t, 1), 's', flush=True)


if __name__ == '__main__':
    main()
