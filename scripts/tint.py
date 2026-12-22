# tint.py - recolours an inked drawing to a few print colours, so a backdrop stays behind the content.
# python tint.py <art_dir> <name> <new_name> "#dark" "#mid" "#light" ["#glow"]
#   glow = colour for lit windows, lamps, gold (everything that was strongly yellow)
import os
import sys
import numpy as np
from PIL import Image

if len(sys.argv) < 7:
    raise SystemExit('usage: tint.py <art_dir> <name> <new_name> "#dark" "#mid" "#light" ["#glow"]')
art, name, new = sys.argv[1:4]
C = [np.array([int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], np.float32) for c in sys.argv[4:]]
dark, mid, light = C[:3]
for i in range(9):
    f = os.path.join(art, f'{name}_{i}.png')
    if not os.path.exists(f):
        break
    a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32)
    c = a[..., :3] / 255
    l = c @ np.array([.35, .5, .15], np.float32)
    u, v = np.clip(l / .45, 0, 1)[..., None], np.clip((l - .45) / .5, 0, 1)[..., None]
    out = (dark * (1 - u) + mid * u) * (1 - v) + light * v
    if len(C) > 3:
        g = (np.clip((np.minimum(c[..., 0], c[..., 1]) - c[..., 2] - .42) * 5, 0, 1) * (c[..., 0] > .7))[..., None]
        out = out * (1 - g) + C[3] * g
    Image.fromarray(np.dstack([out, a[..., 3]]).clip(0, 255).astype(np.uint8)).save(os.path.join(art, f'{new}_{i}.png'))
print('TINT', new)
