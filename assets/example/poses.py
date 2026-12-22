# poses.py - every drawing of this game. This is the EXAMPLE cast (a mining game). Replace it with your own hero, props and place.
# Render:  blender -b --python-exit-code 1 -P <skill>/scripts/blender/render.py -- poses.py raw all 700
from poselib import *

# ---- who is it? One look for every pose, so all drawings show the same character
HERO_LOOK = dict(outfit='overall', eyes='anime', hair='hat',
                 colors=dict(skin=(226, 160, 112), shirt=(244, 236, 214), pants=(46, 84, 148), hair=(196, 78, 34), hair2=(238, 122, 48), iris=(30, 150, 120), shoe=(120, 72, 44), sole=(70, 44, 34)))
HAT = ('helmet', dict(turn=(-6, 0, 0)))


def hero(name, attach=(), hat=HAT, **k):
    pose(name, **{**HERO_LOOK, 'shape': NORMAL, **k, 'attach': [hat, *attach]})


def pick(tip=0, **k):
    """pickaxe in the right fist. tip turns the head round the handle"""
    return ('in_hand', {**dict(what='pickaxe', pos=(0, .75, -.2), turn=(-90, tip, 0), s=1.25), **k})


# ---- the star of the shop: wind-up, smear, hit. Three poses, one camera direction, picture 1.25 : 1
SWING = dict(aspect=(1.25, 1), lens=24)
STRONG = {**HERO, 'Head': 1.6, 'Hand': 1.2}
hero('swing_a', hips=(4, 0, -10), torso=(-12, 0, -20), head=(8, 0, 26), mouth='grin', mood='angry', shape=STRONG,
     armR=arm((138, 0, 30), (22, 0, 0), 'fist', 1.2, wrist=(-64, 0, 0)), armL=arm((58, 0, 40), (60, 0, 0), 'fist', 1.2),
     legR=leg((-18, 0, 0), (-26, 0, 0), (20, 0, 0)), legL=leg((38, 0, 0), (-40, 0, 0), (4, 0, 0)), attach=[pick(20)], camera=cam(8, -4, 9.6, target=(.5, 0, 2.2), roll=-4, **SWING))
hero('swing_b', hips=(14, 0, -2), torso=(12, 0, -4), head=(-8, 0, 8), mouth='scream', mood='angry', shape=STRONG, wind=.7,
     armR=arm((104, 0, 26), (10, 0, 0), 'fist', 1.3, 1.1, wrist=(-66, 0, 0)), armL=arm((-30, 0, -26), (50, 0, 0), 'fist', 1.1),
     legR=leg((-34, 0, 0), (-20, 0, 0), (26, 0, 0)), legL=leg((52, 0, 0), (-52, 0, 0), (4, 0, 0)), attach=[pick(20, s=1.35)], camera=cam(8, 0, 9.6, target=(.5, .3, 1.9), roll=2, **SWING))
hero('swing_c', hips=(-16, 0, 8), torso=(-20, 0, 12), head=(30, 0, -16), mouth='scream', mood='angry', shape=STRONG, wind=1.0,
     armR=arm((78, 0, 14), (6, 0, 0), 'fist', 1.4, 1.2, wrist=(-62, 0, 0)), armL=arm((-40, 0, -40), (56, 0, 0), 'fist', 1.1),
     legR=leg((-24, 0, 0), (-16, 0, 0), (30, 0, 0)), legL=leg((66, 0, 0), (-50, 0, 0), (0, 0, 0)), attach=[pick(-24, s=1.7, pos=(0, 1.0, -.2))], camera=cam(8, 10, 9.6, target=(.3, 1.0, 1.0), roll=5, **SWING))

# ---- two-frame loops
for n, dz, w in (('cash_a', 0, 0), ('cash_b', .5, .8)):
    hero(n, pos=(0, 0, dz), torso=(-6, 0, 0), head=(-4, 0, 0), mouth='scream', wind=w, shape={**NORMAL, 'Head': 1.6},
         armR=arm((162, 44 - dz * 30, 0), (6, 0, 0), 'fist'), armL=arm((162, -44 + dz * 30, 0), (6, 0, 0), 'fist'),
         legR=leg((40 * dz * 2, 0, 8), (-70 * dz * 2, 0, 0)), legL=leg((10, 0, -8), (-20 - 60 * dz, 0, 0)),
         attach=[('in_hand', dict(side=s, what='bundle', pos=(0, 0, -.95), turn=(70, 14, 0), s=.8)) for s in ('Right', 'Left')], camera=cam(0, -4, 9.6, 32, (0, 0, 1.75)))

# ---- single poses with one clear idea each
hero('boss', hat=('crown', {}), hair='locks', hips=(-4, 0, 0), torso=(-8, 0, 6), head=(6, 0, -8), mouth='grin', mood='smug', look=(.5, 0), shape={**NORMAL, 'Head': 1.6},
     armR=arm((20, 0, 24), (104, 0, -30), 'fist'), armL=arm((36, 0, -20), (48, 0, 0), 'open', 1.1),
     legR=leg((88, 0, 14), (-84, 0, 0)), legL=leg((96, 0, -8), (-60, 0, 0), (20, 0, 0)), attach=[('throne', dict(pos=(0, -.75, .1), s=1.2))], camera=cam(-16, -2, 12.5, 40, (0, 0, 1.7)))
hero('panic', torso=(-16, 0, 10), head=(0, 0, -4), mouth='scream', mood='sad', look=(0, -.6), wind=.8, shape={**NORMAL, 'Head': 1.6},
     armR=arm((46, 0, 10), (24, 0, 0), 'open', 1.2), armL=arm((46, 0, -10), (24, 0, 0), 'open', 1.2),
     legR=leg((70, 0, 0), (-80, 0, 0)), legL=leg((-40, 0, 0), (-60, 0, 0), (20, 0, 0)), attach=[('dynamite', dict(pos=(0, 2.1, .15), turn=(8, 18, 10), s=.95))], camera=cam(14, 8, 9.4, 32, (0, .5, 1.3), 4))

# ---- places: drawn once in full colour, recoloured with tint.py
scene('mine', [('mine', {})], camera=cam(0, 5, 46, 48, (0, 0, 5.2), 0, (2.2, 1)))

# ---- symbols: one shared camera, chunky shapes, rendered at 420 and inked with --weight 1.9
icon('gem', [('gem', dict(turn=(0, 12, 14), s=1.15))])
icon('coin', [('coin', dict(turn=(0, 6, -16), s=1.15))])
icon('pick', [('pickaxe', dict(turn=(0, 42, 0), s=.95))])
icon('chest', [('chest', dict(turn=(6, 0, -14), s=.95))])
icon('tnt', [('dynamite', dict(turn=(0, 14, 0), s=.88, pos=(-.1, 0, -.2)))])
icon('gear', [('gear', dict(turn=(0, 0, -12), s=1.1))])
icon('gift', [('gift', dict(pos=(0, 0, -.2), turn=(0, 0, 18), s=.92))])
icon('book', [('book', dict(turn=(0, -8, -12), s=.98))])
icon('clover', [('clover', dict(pos=(0, 0, .1), turn=(0, 8, 0), s=1.25))])
icon('heart', [('heart', dict(turn=(0, -6, 0), s=1.35))])
icon('bolt', [('bolt', dict(turn=(0, 8, 0), s=1.12))])
icon('potion', [('potion', dict(pos=(0, 0, -.25), turn=(0, 12, 0), color='teal'))])
