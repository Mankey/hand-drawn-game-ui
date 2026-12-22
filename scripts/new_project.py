# new_project.py - starts a project folder.
# python new_project.py <folder> [--seed 7] [--example]
#   without --example you get an EMPTY stage: your look, your cast, your screens. --example copies the finished mining demo, to study how it is built.
import argparse
import os
import random
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, '..', 'assets')
ap = argparse.ArgumentParser()
ap.add_argument('folder')
ap.add_argument('--seed', type=int, default=random.randint(1, 900), help='another seed = other brush strokes, splats and paper')
ap.add_argument('--example', action='store_true')
o = ap.parse_args()
if os.path.exists(o.folder) and os.listdir(o.folder):
    raise SystemExit(f'{o.folder} is not empty, pick a new folder')
shutil.copytree(os.path.join(A, 'template'), o.folder, dirs_exist_ok=True)
if o.example:
    for f in os.listdir(os.path.join(A, 'example')):
        if f.endswith(('.js', '.py', '.json')):
            shutil.copy(os.path.join(A, 'example', f), o.folder)
subprocess.run([sys.executable, os.path.join(HERE, 'brushes.py'), os.path.join(o.folder, 'brush'), '--seed', str(o.seed)], check=True)
print(f'project ready: {os.path.abspath(o.folder)}  (brush seed {o.seed})')
print('next: ' + ('python draw.py <project> all' if o.example else 'fill in look.js and style.json, then poses.py, then screens.js'))
