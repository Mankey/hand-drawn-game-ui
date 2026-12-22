# get_font.py - puts a free Google font into the project, so your game does not share its lettering with everybody else.
# python get_font.py <project> "Rubik Mono One"            python get_font.py <project> "Barlow Condensed" --weight 900 --italic
# Then use the printed line in look.js. Google Fonts are free for games; keep the licence note that is written to fonts/LICENSES.txt.
import argparse
import os
import re
import urllib.parse
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument('project')
ap.add_argument('family')
ap.add_argument('--weight', type=int, default=400)
ap.add_argument('--italic', action='store_true')
ap.add_argument('--subset', default='latin', help='latin, latin-ext (Turkish, Polish ...), cyrillic ...')
ap.add_argument('--server', default='https://fonts.googleapis.com/css2')
o = ap.parse_args()
axis = f'ital,wght@1,{o.weight}' if o.italic else f'wght@{o.weight}'
url = f'{o.server}?family={urllib.parse.quote_plus(o.family)}:{axis}&display=block'
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'}), timeout=30).read()
try:
    css = get(url).decode()
except Exception as e:
    raise SystemExit(f'Google Fonts has no "{o.family}" in weight {o.weight}{" italic" if o.italic else ""} ({e}). Check the spelling and weights on fonts.google.com')
blocks = re.findall(r'/\*\s*([\w-]+)\s*\*/\s*(@font-face\s*{.*?})', css, re.S)
want = [b for n, b in blocks if n in ('latin', o.subset)]
if not want:
    raise SystemExit(f'no subset {o.subset}, there is: {[n for n, _ in blocks]}')
if o.subset not in [n for n, _ in blocks]:
    print(f'careful: this font has no {o.subset} letters, only {sorted({n for n, _ in blocks})}')
style, os_dir = 'italic' if o.italic else 'normal', os.path.join(o.project, 'fonts')
os.makedirs(os_dir, exist_ok=True)
out = ''
for i, b in enumerate(want):
    name = f'{o.family.replace(" ", "")}-{o.weight}-{style}{"-" + str(i) if i else ""}.woff2'
    open(os.path.join(os_dir, name), 'wb').write(get(re.search(r'url\((\S+?)\)', b)[1]))
    rng = re.search(r'unicode-range:[^;]+;', b)
    out += f"@font-face{{font-family:'{o.family}';font-style:{style};font-weight:{o.weight};font-display:block;src:url('fonts/{name}') format('woff2');{rng[0] if rng else ''}}}\n"
open(os.path.join(o.project, 'fonts.css'), 'a', encoding='utf-8').write(out)
open(os.path.join(os_dir, 'LICENSES.txt'), 'a', encoding='utf-8').write(f'{o.family}: from Google Fonts, licence and authors: https://fonts.google.com/specimen/{o.family.replace(" ", "+")}/license\n')
print(f"look.js:  d: ['{o.family}', {o.weight}, '{style}'],")
