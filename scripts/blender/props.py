# props.py - simple 3D things that get inked afterwards. Chunky on purpose: thin parts vanish under the brush line.
# Every prop: fn(b, K, pos=(x,y,z), turn=(x,y,z degrees), s=scale, ...). Materials 'P_<name>' use the colours below.
import math
import numpy as np
from shapes import V, rot, euler, D

COLORS = dict(green=(56, 200, 74), greendk=(20, 126, 56), gold=(255, 204, 40), golddk=(232, 136, 14), red=(240, 44, 48), reddk=(164, 16, 38), wood=(186, 112, 52), wooddk=(110, 60, 30), white=(255, 252, 240),
              grey=(158, 168, 190), dark=(52, 48, 70), glass=(158, 234, 250), purple=(154, 74, 240), blue=(40, 146, 246), paper=(250, 236, 200), black=(24, 20, 30), pink=(255, 124, 176), stone=(200, 190, 184),
              teal=(30, 190, 176), tealdk=(14, 118, 122), orange=(255, 138, 36), orangedk=(196, 78, 14), lamp=(255, 244, 170))
REG = {}


def prop(fn):
    """register your own prop so pose files can use it by name"""
    REG[fn.__name__] = fn
    return fn


def place(b, pos, turn, s):
    return b.at(pos, euler(turn), s)


TWO_PI = 2 * math.pi
circle = lambda n: np.linspace(0, TWO_PI, n, endpoint=False)


def dollar(b, s=1.0, mat='P_white', thick=.05):
    p = [(.20, .22), (.05, .32), (-.15, .29), (-.21, .15), (-.08, .03), (.10, -.04), (.21, -.17), (.12, -.31), (-.06, -.33), (-.21, -.23)]
    b.tube([(-x * s, 0, z * s) for x, z in p], thick * s, mat, 26, 6)
    b.tube([(0, 0, .46 * s), (0, 0, -.46 * s)], thick * .8 * s, mat, 3, 6)


# ------------------------------------------------------------------ money
@prop
def bill(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, bend=.25):
    n = 9
    with place(b, pos, turn, s):
        for w, h, m, up in ((1.0, .5, 'P_green', 0), (.88, .38, 'P_white', .012), (.82, .32, 'P_green', .024)):
            x = np.linspace(-w, w, n)
            for sg in (1, -1):
                b.grid(np.stack([np.stack([x, bend * np.sin(x * 2.2) + sg * up, np.full(n, z)], 1) for z in (-h, h)]), m, flip=sg > 0)
        for sg in (1, -1):
            with b.at((0, sg * .05, 0), rot('z', 0 if sg > 0 else math.pi)):
                dollar(b, .55, 'P_white', .07)


@prop
def bundle(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0):
    with place(b, pos, turn, s):
        b.box('P_green', V(2.0, 1.0, .5), 9)
        for z in (-.12, 0, .12):
            with b.at((0, 0, z)):
                b.box('P_greendk', V(2.03, 1.03, .035), 12, 6)
        b.box('P_gold', V(.55, 1.07, .56), 9)
        with b.at((0, 0, .30), rot('x', -math.pi / 2)):
            dollar(b, .6, 'P_white', .08)


@prop
def coin(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, sign=True):
    """standing coin, face to the front"""
    with place(b, pos, turn, s):
        with b.at((0, 0, 0), rot('x', -math.pi / 2)):
            b.lathe([(0, -.2), (.92, -.2), (1.0, -.12), (1.0, .12), (.92, .2), (.78, .2)], 'P_gold', 36)
            b.lathe([(.80, .14), (0, .14)], 'P_golddk', 36)
        if sign:
            with b.at((0, .20, 0)):
                dollar(b, 1.25, 'P_lamp', .10)


@prop
def pile(b, K, pos=(0, 0, 0), wide=3.0, high=2.0, n=26, seed=3, s=.62, what='bundle'):
    """heap of bundles, coins, gems ... whatever 'what' names"""
    r = np.random.RandomState(seed)
    for i in range(n):
        t = (i / n) ** .8
        rad, a = wide * (1 - t) * (.55 + .45 * r.rand()), r.rand() * 6.28
        REG[what](b, None, pos=V(*pos) + V(math.cos(a) * rad, math.sin(a) * rad * .55, high * t), turn=(r.uniform(-24, 24), r.uniform(-24, 24), r.uniform(0, 180)), s=s * r.uniform(.85, 1.1))


@prop
def sack(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, sign=True):
    with place(b, pos, turn, s):
        b.lathe([(0, -1), (.6, -.98), (.95, -.75), (1.05, -.3), (.95, .2), (.62, .62), (.30, .80), (.26, .88), (.42, 1.15), (.34, 1.22), (0, 1.15)], 'P_paper', 26, form=lambda a: 1 + .05 * np.sin(a * 5))
        b.ring(.33, .84, .07, 'P_red', 16)
        if sign:
            with b.at((0, 1.03, -.22), rot('x', -.12)):
                dollar(b, 1.35, 'P_greendk', .07)


# ------------------------------------------------------------------ status, reward
@prop
def crown(b, K, on='Head', up=.62, s=1.0, turn=(0, 0, 0), pos=None):
    """sits on the head (attach=...) or stands free when pos is given"""
    p, R, k = (K.p[on], K.R[on], K.S[on][0] / 1.2) if pos is None else (V(*pos), np.eye(3), 1)
    with b.at(p + R @ V(0, 0, up * k), R @ euler(turn), s * k):
        a = circle(40)
        zig = .42 + .34 * np.abs(((a / TWO_PI * 5) % 1) * 2 - 1)
        for r0, fl in ((.62, True), (.54, False)):
            b.grid(np.stack([np.stack([np.cos(a) * r, np.sin(a) * r, zig if z is None else np.full(40, z)], 1) for z, r in ((0, r0), (.2, r0 * 1.02), (None, r0 * 1.16))]), 'P_gold', close_v=True, flip=fl)
        b.ring(.635, .03, .05, 'P_golddk', 40)
        b.ring(.635, .2, .05, 'P_golddk', 40)
        for i in range(5):
            x = TWO_PI * i / 5
            b.ball((.72 * math.cos(x), .72 * math.sin(x), .80), .10, 'P_red', 10, 8)
            x += math.pi / 5
            b.ball((.645 * math.cos(x), .645 * math.sin(x), .12), .075, 'P_blue', 8, 6)


@prop
def throne(b, K, pos=(0, 0, 0), s=1.0):
    with b.at(pos, None, s):
        with b.at((0, -.9, 1.9)):
            b.box('P_gold', V(3.2, .5, 5.0), 9)
            with b.at((0, .22, .1)):
                b.box('P_red', V(2.5, .3, 4.2), 7)
        with b.at((0, .1, -.15)):
            b.box('P_red', V(2.9, 2.2, .6), 6)
        for d in (-1, 1):
            with b.at((d * 1.55, .15, .25)):
                b.box('P_gold', V(.55, 2.4, 1.5), 7)
            b.ball((d * 1.55, 1.35, 1.05), .42, 'P_golddk')
            b.ball((d * 1.45, -.9, 4.65), .42, 'P_red')
        with b.at((0, 0, -1.0)):
            b.box('P_golddk', V(3.6, 2.6, 1.2), 9)


@prop
def chest(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, fill=('purple', 'red', 'blue')):
    with place(b, pos, turn, s):
        with b.at((0, 0, -.35)):
            b.box('P_wood', V(2.6, 1.7, 1.2), 14)
        with b.at((0, -.75, .25), rot('x', -.9)):
            with b.at((0, .85, .2)):
                b.box('P_wood', V(2.6, 1.7, .7), 5)
                for x in (-1.0, 1.0):
                    with b.at((x, 0, 0)):
                        b.box('P_gold', V(.25, 1.78, .76), 5)
        for x in (-1.0, 1.0):
            with b.at((x, 0, -.35)):
                b.box('P_gold', V(.25, 1.78, 1.26), 14)
        with b.at((0, .9, -.1)):
            b.box('P_gold', V(.5, .2, .55), 7)
        for c, (x, y) in zip(fill, ((-.6, 0), (.1, .15), (.7, -.05))):
            b.ball((x, y, .38), .42, 'P_' + c)


@prop
def gift(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, color='purple', ribbon='gold'):
    c, r = 'P_' + color, 'P_' + ribbon
    with place(b, pos, turn, s):
        b.box(c, V(1.8, 1.8, 1.5), 12)
        with b.at((0, 0, .85), rot('y', .1)):
            b.box(c, V(2.05, 2.05, .45), 12)
            b.box(r, V(.45, 2.12, .5), 12)
            b.box(r, V(2.12, .45, .5), 12)
            for d in (-1, 1):
                b.tube([(0, 0, .2), (d * .5, 0, .75), (d * .95, 0, .55), (d * .6, 0, .22), (0, 0, .2)], [.1, .17, .19, .15, .1], r, 18, 8)
        b.box(r, V(.42, 1.86, 1.53), 12)
        b.box(r, V(1.86, .42, 1.53), 12)


@prop
def gem(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, color='teal', sides=6):
    """cut gem: flat facets, light table on top"""
    a = circle(sides)
    ring = lambda r, z, o=0: np.stack([np.cos(a + o) * r, np.sin(a + o) * r, np.full(sides, z)], 1)
    h = math.pi / sides
    R = [ring(.62, .62, h), ring(1.0, .22), np.repeat([[0, 0, -1.05]], sides, 0)]
    c, dk = 'P_' + color, 'P_' + (color + 'dk' if color + 'dk' in COLORS else color)
    with place(b, pos, turn, s):
        b.add(np.vstack([R[0], [[0, 0, .62]]]), [[sides, i, (i + 1) % sides] for i in range(sides)], 'P_lamp')
        for i in range(sides):
            j = (i + 1) % sides
            b.add([R[1][i], R[0][i], R[1][j]][::-1], [[0, 1, 2]], c)
            b.add([R[0][i], R[0][j], R[1][j]][::-1], [[0, 1, 2]], 'P_white' if i % 3 == 0 else c)
            b.add([R[1][i], R[1][j], R[2][0]][::-1], [[0, 1, 2]], dk if i % 2 else c)


# ------------------------------------------------------------------ stats, boosts
@prop
def heart(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, color='red'):
    t = circle(44)
    x, z = np.sin(t) ** 3, (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16
    with place(b, pos, turn, s):
        L = ((.02, .52), (.35, .50), (.62, .43), (.82, .30), (.95, .13), (1, 0), (.95, -.13), (.82, -.30), (.5, -.4), (.02, -.42))
        b.grid(np.stack([np.stack([x * k, np.full(44, h), z * k + (1 - k) * .1], 1) for k, h in L]), 'P_' + color, close_v=True, flip=True)


@prop
def potion(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, color='red'):
    with place(b, pos, turn, s):
        b.lathe([(0, -1.05), (.55, -1.05), (.92, -.75), (1.0, -.35), (.93, .0)], 'P_' + color, 32)
        b.lathe([(.93, .0), (.70, .38), (.36, .58), (.33, 1.0)], 'P_glass', 32)
        b.lathe([(.33, 1.0), (.46, 1.0), (.46, 1.16), (.30, 1.16)], 'P_white', 24)
        b.lathe([(.28, 1.1), (.31, 1.55), (.22, 1.62), (0, 1.62)], 'P_wood', 16)
        b.ring(.42, .66, .07, 'P_gold', 16)


@prop
def bolt(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, color='gold'):
    p = np.array([(.25, 1.3), (-.75, -.1), (-.12, -.1), (-.45, -1.3), (.75, .25), (.12, .25), (.6, 1.3)])
    n = len(p)
    L = lambda y: np.stack([p[:, 0], np.full(n, y), p[:, 1]], 1)
    with place(b, pos, turn, s):
        for y, fl in ((.2, False), (-.2, True)):
            for T in ((0, 1, 2), (0, 2, 5), (0, 5, 6), (2, 3, 4), (2, 4, 5)):
                b.add(L(y)[list(T)], [[0, 1, 2] if fl else [2, 1, 0]], 'P_' + color)
        b.grid(np.stack([L(.2), L(-.2)]), 'P_' + color, close_v=True)


@prop
def star(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, color='gold', points=5):
    t = circle(points * 2) + math.pi / 2
    r = np.where(np.arange(points * 2) % 2 == 0, 1.15, .55)
    with place(b, pos, turn, s):
        n = points * 2
        o = np.stack([np.cos(t) * r, np.sin(t) * r], 1)
        for sg in (1, -1):
            rim = np.stack([o[:, 0], np.full(n, sg * .16), o[:, 1]], 1)
            b.add(np.vstack([rim, [[0, sg * .48, 0]]]), [[n, (i + 1) % n, i][::sg] for i in range(n)], 'P_' + color)
        b.grid(np.stack([np.stack([o[:, 0], np.full(n, y), o[:, 1]], 1) for y in (.16, -.16)]), 'P_' + color, close_v=True)


@prop
def clover(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0):
    t = circle(26)
    hx, hz = .47 * np.sin(t) ** 3, (13 * np.cos(t) - 3.2 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 30 + .60
    with place(b, pos, turn, s):
        for i in range(4):
            with b.at((0, 0, 0), rot('y', (45 + 90 * i) * D)):
                for y, fl in ((.09, False), (-.09, True)):
                    b.add(np.vstack([np.stack([hx, np.full(26, y), hz], 1), V(0, y * 2.1, .55)]), [[26, (j + 1) % 26, j][::-1 if fl else 1] for j in range(26)], 'P_green')
                b.grid(np.stack([np.stack([hx, np.full(26, y), hz], 1) for y in (.09, -.09)]), 'P_green', close_v=True)
        b.tube([(0, 0, 0), (.12, .02, -.6), (.38, .02, -1.15)], .07, 'P_greendk', 8, 6)


@prop
def clock(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, hour=40):
    with place(b, pos, turn, s):
        with b.at((0, 0, 0), rot('x', -math.pi / 2)):
            b.lathe([(0, -.3), (.9, -.3), (1.0, -.2), (1.0, .2), (.92, .3), (.8, .3)], 'P_red', 32)
            b.lathe([(.82, .26), (0, .26)], 'P_white', 32)
        for w, l in ((hour, .62), (hour * 3 + 60, .42)):
            b.tube([(0, .32, 0), (l * math.sin(w * D), .32, l * math.cos(w * D))], .05, 'P_black', 3, 6)
        for d in (-1, 1):
            b.ball((d * .55, 0, 1.0), (.36, .3, .3), 'P_gold')
            b.tube([(d * .5, 0, -.8), (d * .75, 0, -1.2)], .1, 'P_gold', 3, 6)


@prop
def muscle(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, sleeve='F_jacket'):
    from character import fist
    with place(b, pos, turn, s):
        with b.at((-.55, 0, -.75), rot('y', math.pi / 2 - .25)):
            b.box('F_skin', V(1.05, 1.0, 2.2), 4)
        b.ball((-.55, .05, -.25), (.78, .55, .62), 'F_skin', 20, 14)
        with b.at((-1.35, 0, -.85), rot('y', math.pi / 2 - .25)):
            b.box(sleeve, V(1.35, 1.25, .8), 5)
        with b.at((.62, 0, .2), rot('y', .18)):
            b.box('F_skin', V(.88, .85, 1.9), 5)
            with b.at((0, 0, 1.25), rot('z', .5) @ rot('x', math.pi)):
                fist(b, V(1, 1, .3), 1.12, -1)


@prop
def big_fist(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, glove='P_red', cuff='P_gold'):
    from character import fist
    with b.at(pos, euler(turn) @ rot('x', math.pi / 2), s):
        fist(b, V(1, 1, .3), 2.0, 1, glove)
        with b.at((0, 0, 1.35)):
            b.box(cuff, V(1.75, 1.7, 1.3), 6)


# ------------------------------------------------------------------ menu icons
@prop
def gear(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, color='grey'):
    n = 64
    a = circle(n)
    r = np.where((a / TWO_PI * 8) % 1 < .5, 1.25, .95)
    ring = lambda k, y: np.stack([np.cos(a) * k, np.full(n, y), np.sin(a) * k], 1)
    with place(b, pos, turn, s):
        b.grid(np.stack([ring(.42, -.25), ring(.42, .25), ring(r * .94, .25), ring(r, .16), ring(r, -.16), ring(r * .94, -.25), ring(.42, -.25)]), 'P_' + color, close_v=True)


@prop
def book(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, color='blue'):
    c = 'P_' + color
    with place(b, pos, turn, s):
        b.box('P_paper', V(1.75, .5, 2.3), 14)
        for y in (-.3, .3):
            with b.at((-.05, y, 0)):
                b.box(c, V(1.95, .14, 2.55), 12)
        with b.at((-.98, 0, 0)):
            b.box(c, V(.2, .72, 2.55), 8)
        for x in (.72, -.75):
            for z in (-1.1, 1.1):
                with b.at((x, .36, z)):
                    b.box('P_gold', V(.42, .1, .42), 8)
        with b.at((0, .44, 0), None, (.55, .35, .55)):
            star(b, None)


@prop
def heads(b, K, items=()):
    """only heads (team, friends): items = [((x, y, z), size, (turn), {mouth, eyes, hair ...}), ...]"""
    from character import head, SIZE
    for pos, g, turn, look in items:
        head(b, V(1.2, 1.2, 1.2) * g, look, V(*pos), euler(turn))


@prop
def crate(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, size=(3, 2.2, 1.6)):
    g = size
    with place(b, pos, turn, s):
        b.box('P_wood', V(*g), 12, 8)
        for z in (-.42, 0, .42):
            with b.at((0, 0, z * g[2])):
                b.box('P_wooddk', V(g[0] * 1.02, g[1] * 1.02, .07), 12, 6)
        for x in (-.46, .46):
            with b.at((x * g[0], 0, 0)):
                b.box('P_golddk', V(.22, g[1] * 1.05, g[2] * 1.03), 12, 6)


# ------------------------------------------------------------------ tools and themed things
@prop
def pickaxe(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, color='grey'):
    """handle along z, head on top, tips left and right"""
    with place(b, pos, turn, s):
        b.tube([(0, 0, -1.5), (0, 0, 1.25)], .15, 'P_wood', 4, 8)
        for z in (-1.3, -.95):
            b.ring(.16, z, .06, 'P_red', 10)
        b.tube([(-1.55, 0, .62), (-.9, 0, 1.02), (0, 0, 1.18), (.9, 0, 1.02), (1.55, 0, .62)], [(.05, .04), (.17, .20), (.24, .27), (.17, .20), (.05, .04)], 'P_' + color, 18, 6)
        with b.at((0, 0, 1.18)):
            b.box('P_golddk', V(.55, .55, .56), 7)


@prop
def sword(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, color='glass'):
    with place(b, pos, turn, s):
        b.slab([(-.24, 0), (-.26, 1.9), (0, 2.45), (.26, 1.9), (.24, 0)], .16, 'P_' + color)
        b.box('P_gold', V(1.15, .36, .26), 5)
        b.tube([(0, 0, 0), (0, 0, -.7)], .12, 'P_wooddk', 3, 8)
        b.ball((0, 0, -.82), .19, 'P_red', 12, 8)


@prop
def dynamite(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0, sticks=3):
    with place(b, pos, turn, s):
        for x, y in ((-.42, .1), (.42, .1), (0, -.25), (0, .42))[:sticks] if sticks != 3 else ((-.42, 0), (.42, 0), (0, .42)):
            with b.at((x, y, 0)):
                b.lathe([(0, -1.1), (.36, -1.1), (.40, -1.04), (.40, 1.04), (.36, 1.1), (0, 1.1)], 'P_red', 20)
                b.lathe([(.385, 1.04), (.30, 1.13), (0, 1.13)], 'P_paper', 16)
        for z in (-.45, .35):
            with b.at((0, .12, z)):
                b.box('P_dark', V(1.72, 1.22, .26), 6)
        b.tube([(0, .42, 1.1), (.05, .42, 1.5), (.35, .42, 1.75), (.62, .42, 1.65)], .06, 'P_white', 10, 6)
        with b.at((.70, .42, 1.62), rot('y', .5), .52):
            star(b, None, points=8)


@prop
def helmet(b, K, on='Head', up=.36, s=1.0, turn=(0, 0, 0), pos=None, color='gold'):
    """hard hat with lamp. Use with hair='none' or 'locks'"""
    p, R, k = (K.p[on], K.R[on], K.S[on][0] / 1.2) if pos is None else (V(*pos), np.eye(3), 1)
    c = 'P_' + color
    with b.at(p + R @ V(0, 0, up * k), R @ euler(turn), s * k):
        b.lathe([(.86, -.02), (.90, .03), (.86, .09), (.72, .10), (.70, .30), (.58, .50), (.34, .63), (0, .67)], c, 36, form=lambda a: 1 + .07 * np.clip(np.sin(a), 0, 1))
        b.lathe([(.70, -.02), (.86, -.02)], 'P_dark', 36)
        b.tube([(0, .70, .12), (0, .62, .42), (0, .30, .66), (0, -.1, .70), (0, -.5, .55), (0, -.72, .14)], [.10, .11, .11, .11, .11, .10], 'P_golddk', 18, 6)
        with b.at((0, .74, .30), rot('x', -math.pi / 2)):
            b.lathe([(.26, -.1), (.30, .16), (.24, .20)], 'P_dark', 18)
            b.lathe([(.24, .17), (0, .24)], 'P_lamp', 18)


@prop
def rubble(b, K, items=(), color='stone'):
    """loose rocks: items = [(x, y, z, size), ...]"""
    r = np.random.RandomState(5)
    F = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    for x, y, z, s in items:
        P = np.array([(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], float) * (.6 + .5 * r.rand(8, 3))
        with b.at((x, y, z), rot('z', r.rand() * 6) @ rot('x', r.rand() * 6), s):
            b.add(P, F, 'P_' + color)


@prop
def in_hand(b, K, side='Right', what='bundle', pos=(0, 0, -.25), turn=(0, 0, 0), s=1.0, free=False, **kw):
    """put any prop into a hand (hand_type 'grip' or 'fist'): attach=[('in_hand', dict(what='sword', ...))]
    free=True: stays at the hand but ignores how the wrist is turned, turn=(0, 0, 0) then faces the viewer (signs, pans, cards)"""
    with b.at(K.p[side + 'Hand'], np.eye(3) if free else K.R[side + 'Hand']):
        REG[what](b, None, pos=pos, turn=turn, s=s, **kw)


# ------------------------------------------------------------------ places (backdrops, later tinted to two or three colours)
@prop
def house(b, K, pos=(0, 0, 0), w=3.0, h=3.0, t=2.6, lean=6, roof=1.0, floors=1, turn=0, seed=1, wall='paper', beam='wooddk', tile='red', curl=.42):
    """crooked house. curl = how far the roof corners bend up (0 = plain gable)"""
    r = np.random.RandomState(seed)
    with b.at(pos, rot('z', turn * D) @ rot('y', lean * D)):
        z0 = 0
        for k in range(floors):
            q = 1 - .2 * k
            ww, hh = w * q, h * (1 - .12 * k)
            with b.at((0, 0, z0 + hh / 2)):
                b.box('P_' + wall, V(ww, t * q, hh), 16, 6)
                for x in (-.49, 0, .49):
                    with b.at((x * ww, .02, 0)):
                        b.box('P_' + beam, V(.18, t * q * 1.02, hh), 16, 4)
                for x in (-.25, .25):
                    with b.at((x * ww, t * q / 2, -.02 * hh), rot('y', r.uniform(-.1, .1))):
                        b.box('P_' + beam, V(ww * .30, .12, hh * .50), 16, 4)
                        b.box('P_gold', V(ww * .23, .18, hh * .40), 16, 4)
            z0 += hh
            x = np.linspace(-1, 1, 13)
            for sg in (1, -1):
                G = np.stack([np.stack([x * ww * (.52 + .26 * u), np.full(13, sg * t * q * .82 * u), z0 + roof * (1 - u) ** 1.5 * (1 if k == floors - 1 else .45) + curl * np.abs(x) ** 3 * u - .12 * u], 1) for u in np.linspace(0, 1, 6)])
                b.grid(G, 'P_' + tile, flip=sg > 0)
                b.grid(G - V(0, 0, .22), 'P_' + tile, flip=sg < 0)
                b.grid(np.stack([G[-1], G[-1] - V(0, 0, .22)]), 'P_' + tile, flip=sg > 0)
            z0 += roof * .42 if k < floors - 1 else 0


@prop
def town(b, K, curl=.42, tile='red'):
    """seven crooked houses and lanterns, about 38 studs wide"""
    for i, (x, y, w, h, lean, fl, turn, ro) in enumerate(((-15, -3, 4, 3.4, -7, 2, 14, 1.5), (-9.6, 1.5, 3.4, 2.6, 5, 1, 8, 1.4), (-5.2, -4, 4.4, 4, 4, 3, 0, 1.8), (.4, 2, 3.2, 2.3, -6, 1, -6, 1.3),
                                                          (5.4, -3.5, 4.2, 3.8, -5, 2, -8, 1.8), (10.4, 1.5, 3.6, 2.7, 7, 1, -12, 1.4), (15.4, -3, 4.2, 3.6, 5, 3, -16, 1.7))):
        house(b, None, (x, y, 0), w, h, 2.8, lean, ro, fl, turn, i, tile=tile, curl=curl)
    for x, y in ((-12.4, 3.5), (-2.3, 4), (3.2, 4.2), (13, 4)):
        b.tube([(x, y, 0), (x + .1, y, 1.7)], .12, 'P_wooddk', 3, 6)
        with b.at((x + .1, y, 2.0)):
            b.box('P_gold', V(.62, .62, .8), 4, 6)
    with b.at((0, 0, -.4)):
        b.box('P_green', V(60, 16, .8), 20, 6)


@prop
def mine(b, K):
    """mine entrance: rock walls, timber frame, lamps, rails, crystals"""
    r = np.random.RandomState(8)
    for x in np.arange(-19, 19.1, 2.1):
        k = min(1, abs(x) / 6)
        for j in range(3 if k > .6 else 1):
            z = (3.4 + 2.4 * j if k > .6 else 10.6) + r.uniform(-.5, .5)
            with b.at((x + r.uniform(-.4, .4), -2.5 + r.uniform(-.6, .6) - .5 * j, z - 2.2), rot('y', r.uniform(-.25, .25)) @ rot('z', r.uniform(-.5, .5))):
                b.box('P_stone', V(3.2, 2.6, 3.6) * r.uniform(.85, 1.2), 4, 6, wobble=.12)
    with b.at((0, -4, 4)):
        b.box('P_black', V(9, .4, 9), 12, 4)
    for x in (-3.9, 3.9):
        with b.at((x, .4, 3.4), rot('y', .05 * np.sign(x))):
            b.box('P_wood', V(1.1, 1.2, 7.4), 9, 6)
    with b.at((0, .5, 7.3), rot('y', -.03)):
        b.box('P_wood', V(11, 1.4, 1.2), 9, 6)
    for x in (-2.6, 2.6):
        b.tube([(x, 1.2, 6.8), (x, 1.2, 5.9)], .08, 'P_dark', 3, 6)
        b.ball((x, 1.2, 5.5), .48, 'P_gold')
    for x, y, z, s, t in ((-9.5, 1.4, 1.2, 1.5, 14), (-7.6, 1.9, .7, .9, -16), (8.2, 1.6, 1.3, 1.6, -12), (10.6, 1.8, .8, 1.0, 18), (15.5, 1.2, 1.2, 1.4, 8), (-15.6, 1.2, 1.2, 1.4, -8)):
        gem(b, None, (x, y, z), (180, t, 20), s, 'teal')
    for x in (-1.1, 1.1):
        b.tube([(x * .7, -2, .25), (x * 2.4, 7, .1)], .13, 'P_grey', 6, 6)
    for i in range(5):
        with b.at((0, .2 + i * 1.5, .05)):
            b.box('P_wooddk', V(2.6 + i * .75, .5, .2), 9, 4)
    with b.at((0, 0, -.4)):
        b.box('P_wood', V(60, 18, .8), 20, 6)


@prop
def cloud(b, K, balls=((-1.5, 0, 0, .8), (-.6, .1, .45, 1.0), (.55, 0, .35, .9), (1.5, 0, -.05, .7), (0, .3, -.1, .8))):
    for x, y, z, r in balls:
        b.ball((x, y, z), (r, r * .7, r * .8), 'P_white', 28, 18)
    with b.at((0, 0, -.55)):
        b.box('P_white', V(3.6, 1.0, .5), 2.6)
