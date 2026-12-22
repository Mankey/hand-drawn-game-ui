# sheet.py - many pictures side by side, to judge poses and drawings in one look.
# python sheet.py <out.jpg> <folder> [name,name|all] [--cols 4] [--cell 420] [--bg 90c0b0]
#   folder with .npz = raw poses (fast check before inking), folder with .png/.jpg = finished drawings or film frames
import argparse
import os
import numpy as np
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('folder')
ap.add_argument('names', nargs='?', default='all')
ap.add_argument('--cols', type=int, default=4)
ap.add_argument('--cell', type=int, default=420)
ap.add_argument('--bg', default='b8b0c8')
ap.add_argument('--every', type=int, default=1, help='only every n-th file (film frames)')
o = ap.parse_args()
files = sorted(os.listdir(o.folder))
raw = any(f.endswith('.npz') for f in files)
if o.names == 'all':
    names = [f for f in files if f.endswith('.npz')] if raw else [f for f in files if f.endswith(('_0.png', '.jpg')) or (f.endswith('.png') and not f[:-4].endswith(('_1', '_2')))]
else:
    names = [n + '.npz' if raw else next(f for f in (n, n + '.png', n + '_0.png', n + '.jpg') if f in files) for n in o.names.split(',')]
bg = tuple(int(o.bg[i:i + 2], 16) for i in (0, 2, 4))
C = []
for n in names[::o.every]:
    if raw:
        d = np.load(os.path.join(o.folder, n))
        l = np.clip(d['light'].astype(np.float32), 0, 1)[..., None]
        a = np.where(d['alpha'][..., None], d['color'] * (.45 + .75 * l) + 14, bg)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    else:
        p = Image.open(os.path.join(o.folder, n)).convert('RGBA')
        im = Image.new('RGB', p.size, bg)
        im.paste(p, (0, 0), p)
    im.thumbnail((o.cell, o.cell))
    c = Image.new('RGB', (o.cell, o.cell), bg)
    c.paste(im, ((o.cell - im.width) // 2, (o.cell - im.height) // 2))
    ImageDraw.Draw(c).text((6, 6), n.rsplit('.', 1)[0], fill=(160, 0, 0))
    C.append(c)
cols = min(o.cols, len(C))
S = Image.new('RGB', (cols * o.cell, -(-len(C) // cols) * o.cell), bg)
for i, c in enumerate(C):
    S.paste(c, (i % cols * o.cell, i // cols * o.cell))
S.save(o.out, quality=88)
print('SHEET', o.out, S.size, len(C), 'pictures')
