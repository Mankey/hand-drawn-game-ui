# poses.py - the cast of this game: hero, props, places, icons. Every key is explained in <skill>/references/characters-and-props.md
from poselib import *

# One look for all poses, so every drawing shows the same character
HERO_LOOK = dict(shape=NORMAL, outfit='jacket', eyes='anime', hair='locks', colors=dict())

pose('hello', **HERO_LOOK, mouth='smile', armR=arm((150, 24, 0), (20, 0, 0), 'open', 1.2), camera=cam(-12, 2, 10, 34, (0, 0, .9)))
icon('star', [('star', dict(turn=(0, 10, 0), s=1.2))])
