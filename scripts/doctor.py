# doctor.py - says what is installed, what is missing and what still works without it.
import subprocess
import sys
import shutil
import tools


def version(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return (r.stdout or r.stderr).strip().splitlines()[0]
    except Exception as e:
        return f'does not start ({e})'


ok = True
print('Python ', sys.version.split()[0])
for m, why in (('numpy', 'inking'), ('PIL', 'inking, install the package "pillow"')):
    try:
        print(f'{m:7}', __import__(m).__version__)
    except ImportError:
        ok = False
        print(f'{m:7} MISSING - needed for {why}:  python -m pip install numpy pillow')
for name, path, arg, why in (('Blender', tools.blender(), '--version', 'needed to pose and light characters and props. Free: blender.org. Without it you can only ink finished cut-out pictures (ink.py --image)'),
                             ('Node', shutil.which('node'), '--version', 'needed for test pictures and films (22 or newer). Free: nodejs.org'),
                             ('ffmpeg', tools.ffmpeg(), '-version', 'only needed for films. Free: ffmpeg.org')):
    v = version([path, arg]) if path else ''
    print(f'{name:7}', f'{v}   {path}' if path else f'MISSING - {why}')
    if name == 'Node' and v.startswith('v') and int(v[1:].split('.')[0]) < 22:
        print('        too old, capture.mjs needs Node 22 or newer')
    ok &= bool(path) or name == 'ffmpeg'
print('Browser', tools.browser() or 'MISSING - Chrome or Edge is needed for test pictures and films')
print('\nAll set.' if ok and tools.browser() else '\nSomething is missing, see above.')
