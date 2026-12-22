"""export_sheets.py - packs drawings and cut-out parts into sprite sheets for a game engine.

python export_sheets.py <project> <out> [--art all|name,name] [--cuts folder ...] [--brushes stroke_0,bar_1]
                        [--scale 1] [--versions 3] [--max 1024]

--art      drawings from <project>/art. Default all (tinted places and icons included)
--cuts     folders made with: node capture.mjs <project> <folder> --p shop --cut all
--brushes  strokes and splats, saved white so the engine can tint them
--scale    1 = as large as they were drawn. A phone rarely needs more than .5 to .7 of that

Writes sheet_1.png ..., sprites.json (any engine) and Sprites.luau (Roblox, used by InkUi.luau).
Every sprite: sheet, size in pixels, one position per line version, and "frame" = where the trimmed picture sits:
drawings and brushes as fractions of the full drawing, cut-out parts in screen units (see "kind").
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

GAP = 3


def shrink(im, k):
    """resize with premultiplied alpha, otherwise edges get a dark or light fringe"""
    if k == 1:
        return im
    a = np.asarray(im).astype(np.float32) / 255
    a[..., :3] *= a[..., 3:4]
    size = max(1, round(im.width * k)), max(1, round(im.height * k))
    ch = [np.asarray(Image.fromarray(a[..., i]).resize(size, Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3], 0, 1)
    out = np.zeros((size[1], size[0], 4), np.uint8)
    out[..., 3] = np.round(al * 255)
    for i in range(3):
        out[..., i] = np.round(np.clip(np.where(al > 1 / 512, ch[i] / np.maximum(al, 1e-3), 0), 0, 1) * 255)
    return Image.fromarray(out)


def box(im):
    a = np.asarray(im)[..., 3] > 8
    if not a.any():
        return None
    ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
    return int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1


def bleed(im):
    """engines blend with the colour of transparent pixels: give them the colour of their neighbours, still invisible"""
    a = np.asarray(im).copy()
    solid = Image.fromarray(np.where(a[..., 3:4] > 0, a[..., :3], 0).astype(np.uint8))
    mask = Image.fromarray(((a[..., 3] > 0) * 255).astype(np.uint8))
    col = np.asarray(solid.filter(ImageFilter.BoxBlur(3))).astype(np.float32)
    m = np.asarray(mask.filter(ImageFilter.BoxBlur(3))).astype(np.float32) / 255
    near = (a[..., 3] == 0) & (m > .01)
    a[near, :3] = np.clip(col[near] / m[near, None], 0, 255)
    return Image.fromarray(a)


def load(name, files, scale, kind, place, white=False):
    ims = [Image.open(f).convert('RGBA') for f in files]
    boxes = [b for b in map(box, ims) if b]
    if not boxes:
        print('  empty, skipped:', name)
        return None
    b = min(q[0] for q in boxes), min(q[1] for q in boxes), max(q[2] for q in boxes), max(q[3] for q in boxes)
    frame = place(b, ims[0].size)
    ims = [shrink(i.crop(b), scale) for i in ims]
    if white:
        ims = [Image.merge('RGBA', [Image.new('L', i.size, 255)] * 3 + [i.getchannel('A')]) for i in ims]
    return dict(name=name, kind=kind, frame=[round(float(v), 4) for v in frame], ims=ims, w=ims[0].width, h=ims[0].height)


def versions(folder, name, n):
    return [f for f in (folder / f'{name}_{i}.png' for i in range(n)) if f.exists()]


def pack(cells, top):
    """max-rects, largest first. cells: [w, h] -> [(sheet, x, y)]"""
    free, out = [], [None] * len(cells)
    for i in sorted(range(len(cells)), key=lambda i: (-max(cells[i]), -cells[i][0] * cells[i][1])):
        w, h = cells[i][0] + GAP, cells[i][1] + GAP
        best = min(((min(r[2] - w, r[3] - h), s, r) for s, F in enumerate(free) for r in F if r[2] >= w and r[3] >= h), default=None)
        if best is None:
            free.append([(0, 0, top + GAP, top + GAP)])
            best = 0, len(free) - 1, free[-1][0]
        _, s, (x, y, _, _) = best
        out[i], new = (s, x, y), []
        for fx, fy, fw, fh in free[s]:
            if x >= fx + fw or x + w <= fx or y >= fy + fh or y + h <= fy:
                new.append((fx, fy, fw, fh))
                continue
            new += [q for q in ((fx, fy, x - fx, fh), (x + w, fy, fx + fw - x - w, fh), (fx, fy, fw, y - fy), (fx, y + h, fw, fy + fh - y - h)) if q[2] > 6 and q[3] > 6]
        free[s] = [a for k, a in enumerate(new) if not any(j != k and b[0] <= a[0] and b[1] <= a[1] and b[0] + b[2] >= a[0] + a[2] and b[1] + b[3] >= a[1] + a[3] and (a != b or j < k) for j, b in enumerate(new))]
    return out, len(free)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('project', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--art', default='all')
    p.add_argument('--cuts', type=Path, nargs='*', default=[])
    p.add_argument('--brushes', default='')
    p.add_argument('--scale', type=float, default=1)
    p.add_argument('--versions', type=int, default=3)
    p.add_argument('--max', type=int, default=1024)
    a = p.parse_args()

    art, S = a.project / 'art', []
    names = sorted({f.stem[:-2] for f in art.glob('*_0.png')}) if a.art == 'all' else [n for n in a.art.split(',') if n and a.art != 'none']
    part = lambda b, s: (b[0] / s[0], b[1] / s[1], (b[2] - b[0]) / s[0], (b[3] - b[1]) / s[1])
    for n in names:
        files = versions(art, n, a.versions)
        if not files:
            raise SystemExit(f'no drawing "{n}" in {art}')
        S.append(load(n, files, a.scale, 'drawing', part))
    for n in filter(None, a.brushes.split(',')):
        S.append(load(n, [a.project / 'brush' / f'{n}.png'], a.scale, 'brush', part, True))
    for folder in a.cuts:
        info = json.loads((folder / 'cuts.json').read_text())
        k, m = info['scale'], info['margin']
        for n in info['names']:
            S.append(load(n, versions(folder, n, a.versions), a.scale, 'part', lambda b, s: (b[0] / k - m, b[1] / k - m, (b[2] - b[0]) / k, (b[3] - b[1]) / k)))
    S = [s for s in S if s]
    double = {s['name'] for s in S if sum(q['name'] == s['name'] for q in S) > 1}
    if double:
        raise SystemExit(f'these names exist twice, rename one: {", ".join(sorted(double))}')
    for s in S:                                                     # a sprite larger than a sheet: shrink it and say so
        if max(s['w'], s['h']) > a.max:
            k = a.max / max(s['w'], s['h'])
            s['ims'] = [shrink(i, k) for i in s['ims']]
            s['w'], s['h'] = s['ims'][0].size
            print(f'  {s["name"]} was too large for a sheet, now {s["w"]}x{s["h"]}')

    cells = [(s, i) for s in S for i in range(len(s['ims']))]
    spots, n = pack([(s['w'], s['h']) for s, _ in cells], a.max)
    sheets = [Image.new('RGBA', (a.max, a.max), (0, 0, 0, 0)) for _ in range(n)]
    for s in S:
        s['at'] = [None] * len(s['ims'])
    for (s, i), (k, x, y) in zip(cells, spots):
        sheets[k].paste(s['ims'][i], (x, y))
        s['at'][i] = (k + 1, x, y)

    a.out.mkdir(parents=True, exist_ok=True)
    for i, im in enumerate(sheets, 1):
        b = box(im)
        bleed(im.crop((0, 0, b[2], b[3]))).save(a.out / f'sheet_{i}.png', optimize=True)
        print(f'sheet_{i}.png  {b[2]}x{b[3]}')
    (a.out / 'sprites.json').write_text(json.dumps({s['name']: dict(kind=s['kind'], size=[s['w'], s['h']], frame=s['frame'], at=s['at']) for s in S}, indent=1))
    lua = ['-- Written by export_sheets.py. Upload the sheets, then put their ids here. at = { sheet, x, y } per line version.', 'return {', '\tSheets = {']
    lua += [f'\t\t"rbxassetid://0", -- sheet_{i}.png' for i in range(1, n + 1)] + ['\t},', '\tSprites = {']
    for s in S:
        lua.append('\t\t["%s"] = { kind = "%s", size = Vector2.new(%d, %d), frame = { %s }, at = { %s } },' % (s['name'], s['kind'], s['w'], s['h'], ', '.join('%g' % v for v in s['frame']), ', '.join('{ %d, %d, %d }' % q for q in s['at'])))
    (a.out / 'Sprites.luau').write_text('\n'.join(lua + ['\t},', '}', '']), encoding='utf-8', newline='\n')
    print(f'{len(S)} sprites, {len(cells)} pictures, {n} sheets in {a.out}')


if __name__ == '__main__':
    main()
