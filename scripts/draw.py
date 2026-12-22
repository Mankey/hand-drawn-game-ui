# draw.py - poses.py -> finished drawings in <project>/art. The one command you use all the time.
# python draw.py <project> all|name,name [--preview] [--jobs 2] [--versions 3]
#   --preview  small grey-shaded contact sheet (<project>/preview.jpg), no inking. Do this until the poses are right: a few seconds per pose, one to two minutes for twenty.
#   --ink-only draws the lines again without Blender: for trying another style, line colour or weight
# Style, line colour, sizes and tints come from <project>/style.json
import argparse
import json
import os
import re
import subprocess
import sys
import tools

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('project')
ap.add_argument('names')
ap.add_argument('--preview', action='store_true')
ap.add_argument('--ink-only', action='store_true')
ap.add_argument('--jobs', type=int, default=2, help='programs running side by side; each Blender needs about 0.5 GB of memory')
ap.add_argument('--versions', type=int, default=3)
o = ap.parse_args()
p = os.path.abspath(o.project)
st = dict(style='manga', ink='#140e18', figure_size=1100, icon_size=460, icon_weight=1.5, tints={}, sizes={}, weights={})
f = os.path.join(p, 'style.json')
if os.path.exists(f):
    st.update(json.load(open(f, encoding='utf-8')))
tints = st['tints']


def run_all(cmds, keep):
    """run commands side by side, print only the interesting lines"""
    bad, live = 0, []
    cmds = list(cmds)
    while cmds or live:
        while cmds and len(live) < o.jobs:
            live.append(subprocess.Popen(cmds.pop(0), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace'))
        q = live.pop(0)
        out = q.communicate()[0]
        lines = [x for x in out.splitlines() if re.match(keep, x)]
        print('\n'.join(lines), flush=True)
        if q.returncode:
            bad = 1
            print('FAILED:\n' + '\n'.join(out.splitlines()[-25:]), flush=True)
    if bad:
        raise SystemExit(1)


def split(names):
    k = max(1, min(o.jobs, len(names) // 3 or 1))
    return [names[i::k] for i in range(k)]


text = open(os.path.join(p, 'poses.py'), encoding='utf-8').read()
bl = tools.blender()
if not bl and not o.ink_only:
    raise SystemExit('Blender not found. Install it from blender.org or set BLENDER_PATH.')
R = [bl or '', '-b', '--python-exit-code', '1', '-P', os.path.join(HERE, 'blender', 'render.py'), '--', os.path.join(p, 'poses.py')]
if o.names == 'all' and o.ink_only:
    names = sorted(x[:-4] for x in os.listdir(os.path.join(p, 'raw')) if x.endswith('.npz'))
elif o.names == 'all':
    r = subprocess.run(R + [p, 'list'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'^NAMES (.*)$', r.stdout, re.M)
    if not m:
        raise SystemExit('poses.py has an error:\n' + (r.stdout + r.stderr)[-2500:])
    names = m[1].split(',')
else:
    names = [n for n in o.names.split(',')]
only = [n for n in names if n in tints]                       # tints of drawings that exist already
names = [n for n in names if n not in tints]
raw, art = os.path.join(p, 'raw_preview' if o.preview else 'raw'), os.path.join(p, 'art')
icons, figs = [n for n in names if n.startswith('ic_')], [n for n in names if not n.startswith('ic_')]
own = {} if o.preview else st['sizes']                        # drawings that are shown much larger get their own size
jobs = [(g, s) for G, s in ((figs, 400 if o.preview else st['figure_size']), (icons, 260 if o.preview else st['icon_size'])) for g in split([n for n in G if n not in own]) if g] + [([n], own[n]) for n in names if n in own]
if not o.ink_only:
    run_all([R + [raw, ','.join(g), str(s), '3'] for g, s in jobs], r'POSE|MODEL')
if o.preview:
    subprocess.run([sys.executable, os.path.join(HERE, 'sheet.py'), os.path.join(p, 'preview.jpg'), raw, ','.join(names), '--cols', '5', '--cell', '360'], check=True)
    raise SystemExit(0)
I = [sys.executable, os.path.join(HERE, 'ink.py'), raw, art]
ex = ['--style', st['style'], '--ink', st['ink'], '--versions', str(o.versions)]
run_all([I + [n] + ex + ['--scale', '0.6', '--weight', str(st['weights'].get(n, st['icon_weight'] if n in icons else 1))] for n in names], 'INK')
run_all([[sys.executable, os.path.join(HERE, 'tint.py'), art, v[0], k, *v[1:]] for k, v in tints.items() if v[0] in names or k in only], 'TINT')
print('drawings are in', art)
