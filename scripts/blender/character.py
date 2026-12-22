# character.py - a blocky, fully posable character (Roblox R15 proportions) made only to be drawn, never exported.
# Everything is set from the pose file: see references/characters-and-props.md
import math
import numpy as np
from shapes import V, rot, euler, D

SIZE = dict(Head=(1.2, 1.2, 1.2), UpperTorso=(2, 1.6, 1), LowerTorso=(2, .4, 1), UpperArm=(1, 1.169, 1), LowerArm=(1, 1.052, 1),
            Hand=(1, .3, 1), UpperLeg=(1, 1.217, 1), LowerLeg=(1, 1.193, 1), Foot=(1, .3, 1))

# Material colours of the character. Override any of them per pose with colors={...}
COLORS = dict(skin=(232, 170, 120), jacket=(236, 120, 40), shirt=(250, 240, 216), pants=(44, 78, 120), shoe=(250, 248, 240), sole=(196, 200, 212),
              hair=(86, 50, 40), hair2=(122, 72, 52), lens=(40, 200, 210), frame=(255, 206, 60), mouth=(28, 14, 18), cord=(250, 250, 250),
              teeth=(255, 255, 255), tongue=(236, 74, 82), eye=(254, 254, 254), iris=(38, 120, 190), pupil=(18, 12, 20), brow=(60, 34, 30), cap=(220, 50, 50))          # 'face' follows 'skin' unless you set it
# drawn with the thin pen instead of the fat brush
FINE = ('teeth', 'tongue', 'mouth', 'lens', 'frame', 'eye', 'iris', 'pupil', 'cord')


class Body:
    """forward kinematics: hips -> torso -> head/arms, hips -> legs. All angles in degrees."""

    def __init__(s, P):
        k = {n: np.ones(3) for n in SIZE}
        for n, w in P.get('shape', {}).items():       # stretch body parts: number or (x, height, depth)
            for m in {'Arm': ('UpperArm', 'LowerArm'), 'Leg': ('UpperLeg', 'LowerLeg')}.get(n, (n,)):
                k[m] = k[m] * np.array(w if isinstance(w, tuple) else (w,) * 3, float)
        s.S = {n: V(SIZE[n][0] * k[n][0], SIZE[n][2] * k[n][2], SIZE[n][1] * k[n][1]) for n in SIZE}
        at = lambda n, x, y: V(x * k[n][0], 0, y * k[n][1])
        s.p, s.R, s.arm = {}, {}, {}
        hips = euler(P.get('hips', (0, 0, 0)))
        o = V(*P.get('pos', (0, 0, 0)))
        s.p['LowerTorso'], s.R['LowerTorso'] = o, hips
        torso = hips @ euler(P.get('torso', (0, 0, 0)))
        T = s.p['UpperTorso'] = o + hips @ at('LowerTorso', 0, .2) + torso @ at('UpperTorso', 0, .8)
        s.R['UpperTorso'] = torso
        head = torso @ euler(P.get('head', (0, 0, 0)))
        nk = T + torso @ at('UpperTorso', 0, .8)
        s.neck = (nk, nk + torso @ V(0, 0, P.get('neck', 0)))
        s.p['Head'], s.R['Head'] = s.neck[1] + head @ at('Head', 0, .6), head
        for side, d in (('Left', -1), ('Right', 1)):
            a = P.get('arm' + side[0], {})
            big, long = a.get('big', 1.0), a.get('long', 1.0)
            s.arm[side] = (big, long, a.get('hand_type', 'grip'))
            sh = T + torso @ at('UpperTorso', d * 1.0, .563)
            M = torso @ euler(a.get('shoulder', (0, -d * 9, 0)))
            c = sh - M @ at('UpperArm', -d * .5, .394)
            s.p[side + 'UpperArm'], s.R[side + 'UpperArm'] = c, M
            e = c + M @ at('UpperArm', 0, -.334)
            M2 = M @ euler(a.get('elbow', (12, 0, 0)))
            c2 = e - M2 @ (at('LowerArm', 0, .259) * long)
            s.p[side + 'LowerArm'], s.R[side + 'LowerArm'] = c2, M2
            w = c2 + M2 @ (at('LowerArm', 0, -.501) * long)
            M3 = M2 @ euler(a.get('wrist', (0, 0, 0)))
            s.p[side + 'Hand'], s.R[side + 'Hand'] = w - M3 @ at('Hand', 0, .125) * big, M3
            b = P.get('leg' + side[0], {})
            hp = o + hips @ at('LowerTorso', d * .5, -.2)
            B = hips @ euler(b.get('hip', (0, 0, 0)))
            c = hp - B @ at('UpperLeg', 0, .421)
            s.p[side + 'UpperLeg'], s.R[side + 'UpperLeg'] = c, B
            kn = c + B @ at('UpperLeg', 0, -.401)
            B2 = B @ euler(b.get('knee', (0, 0, 0)))
            c = kn - B2 @ at('LowerLeg', 0, .379)
            s.p[side + 'LowerLeg'], s.R[side + 'LowerLeg'] = c, B2
            an = c + B2 @ at('LowerLeg', 0, -.547)
            B3 = B2 @ euler(b.get('foot', (0, 0, 0)))
            s.p[side + 'Foot'], s.R[side + 'Foot'] = an - B3 @ at('Foot', 0, .102), B3


# ------------------------------------------------------------------ hands (fingers point to -z)
def fist(b, s, big, d, mat='F_skin'):
    g = s * big
    b.box(mat, V(g[0] * .92, g[1] * .86, g[0] * .84), 5)
    for i in range(4):
        with b.at(((-.345 + .23 * i) * g[0], g[1] * .10, -g[0] * .36)):
            b.box(mat, V(g[0] * .225, g[1] * .82, g[0] * .30), 3.2, 6)
    with b.at((-d * g[0] * .30, g[1] * .47, -g[0] * .06), rot('y', d * .9)):
        b.box(mat, V(g[0] * .26, g[1] * .24, g[0] * .62), 3, 6)


def grip(b, s, big, mat='F_skin'):
    """C-shaped toy hand, things stick through it along y"""
    s = s * big
    r = s[0] * .5
    aa = np.linspace(-.62, math.pi + .62, 18)
    m = np.stack([np.cos(aa) * r * .72, 0 * aa, np.sin(aa) * r * .68 - r * .42], 1)
    q = np.linspace(0, 2 * math.pi, 16, endpoint=False)
    u, v = np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .45, np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .45
    G = np.zeros((len(aa), 16, 3))
    for i, x in enumerate(aa):
        G[i] = m[i] + V(0, 1, 0) * (u * s[1] * .44)[:, None] + V(math.cos(x), 0, math.sin(x)) * (v * r * .27)[:, None]
    b.grid(G, mat, close_v=True)
    for i, fl in ((0, True), (-1, False)):
        F = [[16, j, (j + 1) % 16] for j in range(16)]
        b.add(np.vstack([G[i], G[i].mean(0)]), [f[::-1] if fl else f for f in F], mat)


def open_hand(b, s, big, d, mat='F_skin'):
    g = s * big
    b.box(mat, V(g[0] * .86, g[1] * .42, g[0] * .72), 4)
    for i, w in enumerate((-20, -7, 7, 20)):
        with b.at(((-.32 + .213 * i) * g[0], 0, -g[0] * .36), rot('y', -w * D)):
            with b.at((0, 0, -g[0] * .24)):
                b.box(mat, V(g[0] * .19, g[1] * .30, g[0] * .56), 3, 6)
    with b.at((-d * g[0] * .52, 0, -g[0] * .02), rot('y', d * 55 * D)):
        b.box(mat, V(g[0] * .20, g[1] * .30, g[0] * .46), 3, 6)


# ------------------------------------------------------------------ body
def figure(b, K, P):
    part = lambda n: b.at(K.p[n], K.R[n])
    w, outfit = K.S['UpperTorso'], P.get('outfit', 'jacket')
    with part('UpperTorso'):
        b.box('F_shirt', w * .985, 9)
        if outfit in ('jacket', 'vest'):              # open jacket with collar
            n, e = 48, 2 / 7
            a = np.linspace(math.pi / 2 + .24, math.pi / 2 + 2 * math.pi - .24, n)
            pw = lambda x: np.sign(x) * np.abs(x) ** e
            G = np.zeros((14, n, 3))
            for i, z in enumerate(np.linspace(-.62, .5, 14)):
                g = 1.06 + (.04 if i < 2 else 0) - .10 * max(0, (z - .38) / .12)
                G[i, :, 0], G[i, :, 1], G[i, :, 2] = pw(np.cos(a)) * w[0] / 2 * g, pw(np.sin(a)) * w[1] / 2 * (g + .06), z * w[2]
            b.grid(G, 'F_jacket', flip=True)
            b.grid(G * V(.975, .96, 1), 'F_jacket')
            b.tube([(-.27 * w[0], w[1] * .30, .5 * w[2]), (-.32 * w[0], -.25 * w[1], .57 * w[2]), (0, -w[1] * .60, .54 * w[2]), (.32 * w[0], -.25 * w[1], .57 * w[2]), (.27 * w[0], w[1] * .30, .5 * w[2])],
                   [.05, .15, .20, .15, .05], 'F_jacket', 20, 10)
        if outfit == 'overall':
            with b.at((0, .06, -.16 * w[2])):
                b.box('F_pants', w * V(.72, 1.02, .72), 9)
            for d in (-1, 1):
                b.tube([(d * .27 * w[0], w[1] * .55, .1 * w[2]), (d * .30 * w[0], w[1] * .53, .5 * w[2]), (d * .30 * w[0], 0, .54 * w[2]), (d * .30 * w[0], -w[1] * .54, .3 * w[2])], .11, 'F_pants', 14, 6)
                b.ball((d * .27 * w[0], w[1] * .62, .16 * w[2]), .10, 'F_frame', 10, 8)
    with part('LowerTorso'):
        b.box('F_pants', K.S['LowerTorso'] * V(.99, .99, 1.05), 9)
    sleeve = {'jacket': 'F_jacket'}.get(outfit, 'F_shirt')
    for side, d in (('Left', -1), ('Right', 1)):
        big, long, kind = K.arm[side]
        with part(side + 'UpperArm'):
            b.box(sleeve, K.S['UpperArm'] * V(1.04, 1.06, 1.06), 6, wobble=.03)
        s = K.S['LowerArm'] * V(1, 1, long)
        with part(side + 'LowerArm'):
            b.box('F_skin', s * V(.86, .86, 1.0), 6, bottom=.92)
            if outfit == 'jacket':
                with b.at((0, 0, s[2] * .22)):
                    b.box(sleeve, V(s[0] * 1.08, s[1] * 1.10, s[2] * .66), 6, wobble=.05, freq=3)
        with part(side + 'Hand'):
            h = K.S['Hand']
            fist(b, h, big, d) if kind == 'fist' else open_hand(b, h, big, d) if kind == 'open' else grip(b, h, big)
        with part(side + 'UpperLeg'):
            b.box('F_pants', K.S['UpperLeg'] * V(.97, .98, 1.05), 7, wobble=.012)
        with part(side + 'LowerLeg'):
            b.box('F_pants', K.S['LowerLeg'] * V(.99, 1.0, 1.02), 7, wobble=.018)
        with part(side + 'Foot'):
            s = K.S['Foot']
            with b.at((0, .10 * s[1], .02)):
                b.box('F_shoe', V(s[0] * .98, s[1] * 1.22, .62 * s[2] / .3), 2.7)
            with b.at((0, .12 * s[1], -s[2] * .33)):
                b.box('F_sole', V(s[0] * 1.02, s[1] * 1.27, s[2] * .40), 4)
    if P.get('neck'):
        b.tube([K.neck[0] - V(0, 0, .1), K.neck[1] + V(0, 0, .15)], .3, 'F_skin', 6, 14)
    head(b, K.S['Head'], P, K.p['Head'], K.R['Head'])


# ------------------------------------------------------------------ head
def head(b, size, P, pos, R):
    with b.at(pos, R, size / 1.2 * P.get('head_size', 1.0)):
        b.lathe([(0, -.6), (.36, -.6), (.47, -.57), (.55, -.48), (.585, -.36), (.6, -.15), (.6, .2), (.58, .38), (.53, .5), (.42, .58), (.25, .6), (0, .6)], 'F_face', 40)
        front = lambda x: math.sqrt(max(0, .36 - x * x))
        on = lambda x, z, h: np.stack([x, np.array([front(v) for v in x]) + h, np.clip(z, -.585, .59)], 1)

        def decal(x, z, h, m):
            """flat shape wrapped on the front of the head, h = height above the skin"""
            n = len(x)
            b.add(np.vstack([on(x, z, h), on(np.array([x.mean()]), np.array([z.mean()]), h)]), [[n, (i + 1) % n, i] for i in range(n)], m)
        q = np.linspace(0, 2 * math.pi, 30, endpoint=False)
        mouth(b, P.get('mouth', 'flat'), q, decal, front)
        eyes(b, P.get('eyes', 'anime'), P.get('look', (0, 0)), P.get('mood', 'happy'), q, decal, front)
        hair(b, P.get('hair', 'locks'), P.get('wind', 0.0))


def mouth(b, kind, q, decal, front):
    if kind == 'flat':
        b.tube([(-.16, front(.16), -.27), (0, .605, -.275), (.17, front(.17), -.262)], [.018, .026, .018], 'F_mouth', 10, 8)
    elif kind == 'smile':
        b.tube([(-.22, front(.22), -.22), (-.10, front(.1) + .005, -.295), (.08, front(.08) + .005, -.30), (.24, front(.24), -.20)], [.016, .028, .028, .016], 'F_mouth', 14, 8)
    elif kind == 'scream':
        mx, mz = .235 * np.cos(q), .165 * np.sin(q) - .03 * np.cos(2 * q)
        decal(mx, mz - .32, .012, 'F_mouth')
        decal(mx * .72, np.clip(mz * .9, .055, 1) - .308, .022, 'F_teeth')
        decal(mx * .52, mz * .42 - .405, .022, 'F_tongue')
    elif kind == 'grin':                              # crooked half-moon full of teeth
        mx, mz = .30 * np.cos(q), np.where(np.sin(q) > 0, .035, .15) * np.sin(q) + .055 * np.abs(np.cos(q)) ** 2 + .02 * np.cos(q)
        decal(mx, mz - .29, .012, 'F_mouth')
        decal(mx * .88, mz * .74 - .294, .022, 'F_teeth')
        for i in (-2, -1, 0, 1, 2):
            x = i * .085
            b.tube([(x, front(x) + .026, -.255), (x, front(x) + .026, -.375 + abs(i) * .018)], .006, 'F_mouth', 3, 4)


def eyes(b, kind, look, mood, q, decal, front):
    if kind not in ('dots', 'anime', 'glasses', 'closed', 'none'):
        raise SystemExit(f'unknown eyes "{kind}": dots, anime, glasses, closed, none')
    for d in (-1, 1):
        if kind == 'dots':
            decal(d * .20 + .05 * np.cos(q), .06 + .10 * np.sin(q), .014, 'F_pupil')
        elif kind == 'anime':                         # big eyes: white, iris, pupil, two highlights, fat lid
            ex, lx, lz = d * .235, look[0] * .05, look[1] * .05
            decal(ex + .150 * np.cos(q), .045 + .175 * np.sin(q), .012, 'F_eye')
            decal(ex + lx - d * .015 + .098 * np.cos(q), .035 + lz + .135 * np.sin(q), .018, 'F_iris')
            decal(ex + lx - d * .015 + .055 * np.cos(q), .030 + lz + .085 * np.sin(q), .024, 'F_pupil')
            decal(ex + lx - .045 + .034 * np.cos(q), .100 + lz + .038 * np.sin(q), .030, 'F_teeth')
            decal(ex + lx + .035 + .016 * np.cos(q), -.035 + lz + .018 * np.sin(q), .030, 'F_teeth')
            b.tube([(ex - .16, front(ex - .16) + .02, .12 if d > 0 else .10), (ex, front(ex) + .03, .235), (ex + .16, front(min(.59, abs(ex + .16))) + .02, .10 if d > 0 else .12)], [.014, .034, .014], 'F_pupil', 12, 6)
        elif kind == 'closed':                        # asleep, happy or in pain, depending on the brows
            b.tube([(d * .235 + x, front(abs(d * .235 + x)) + .025, z) for x, z in ((-.16, .09), (-.08, .01), (0, -.02), (.08, .01), (.16, .09))], [.016, .034, .038, .034, .016], 'F_pupil', 14, 6)
        elif kind == 'glasses':
            x, z = .245 + .20 * np.cos(q) + .02 * np.sin(q), .05 + .16 * np.sin(q) - .03 * np.cos(q) * (np.sin(q) < 0)
            y = np.array([front(v) for v in x]) + .075
            pf = np.stack([x * d, y, z], 1)
            b.tube(pf, .038, 'F_frame', raw=True, closed=True, sides=6)
            F = [[len(q), i, (i + 1) % len(q)] for i in range(len(q))]
            for G in (F, [f[::-1] for f in F]):
                b.add(np.vstack([pf, pf.mean(0) + V(0, .03, 0)]), G, 'F_lens')
            for u, br in ((-.075, .055), (.035, .022)):      # two slanted light streaks
                L = [(.215 + u, .15), (.215 + u + br, .15), (.145 + u + br, -.04), (.145 + u, -.04)]
                b.add(np.array([(d * a, front(a) + .115, zq) for a, zq in L]), [[0, 1, 2, 3], [3, 2, 1, 0]], 'F_teeth')
            b.tube([(d * .43, front(.43) + .07, .09), (d * .60, .22, .08), (d * .62, -.1, .06)], .022, 'F_frame', 8, 6)
        if kind in ('dots', 'anime', 'closed') and mood:        # brows carry the feeling
            i, o = {'angry': (.21, .37), 'sad': (.40, .27), 'happy': (.33, .33), 'smug': (.27, .33)}[mood]
            if mood == 'smug' and d > 0:
                i, o = .36, .44
            b.tube([(d * .09, front(.09) + .03, i), (d * .22, front(.22) + .035, (i + o) / 2 + .035), (d * .37, front(.37) + .03, o)], [.026, .042, .020], 'F_brow', 10, 6)
    if kind == 'glasses':
        b.tube([(-.07, .66, .09), (0, .68, .11), (.07, .66, .09)], .022, 'F_frame', 6, 6)


def hair(b, kind, wind):
    rn = np.random.RandomState(4)
    if kind == 'none':
        return
    cap = [(.60, .30), (.63, .34), (.65, .40), (.60, .52), (.47, .64), (.27, .70), (0, .72)]
    if kind == 'cap':
        b.lathe([(.64, .24), (.66, .34), (.63, .50), (.50, .66), (.28, .75), (0, .78)], 'F_cap', 32)
        n = 15
        a = np.linspace(math.pi * .12, math.pi * .88, n)
        top = np.stack([np.stack([np.cos(a) * r, np.sin(a) * r * k, np.full(n, z) - .10 * np.abs(np.cos(a)) * (k - 1) * 3], 1) for r, k, z in ((.64, 1.0, .30), (.70, 1.25, .29), (.74, 1.55, .25))])
        b.grid(top, 'F_cap', flip=True)
        b.grid(top - V(0, 0, .06), 'F_cap')
        b.grid(np.stack([top[-1], top[-1] - V(0, 0, .06)]), 'F_cap', flip=True)
        b.ball((0, 0, .79), .07, 'F_cap', 10, 6)
        b.lathe([(.60, -.25), (.64, -.1), (.645, .28)], 'F_hair', 24, math.pi, math.pi * 2)
        return
    under = kind == 'hat'                              # 'hat' = locks that only show below a helmet or crown
    with b.at((0, -.03, 0)):
        if not under:
            b.lathe(cap, 'F_hair', 32)
        b.lathe([(.60, -.2), (.65, -.1), (.655, .2)], 'F_hair', 24, math.pi, math.pi * 2)
    prof = [(-1, -.5), (-.85, .4), (-.4, .75), (0, .5), (.4, .8), (.85, .4), (1, -.5)]
    if kind == 'spikes':                              # fat spikes up and back
        for k, (n, r0, z0, ln) in enumerate(((9, .50, .42, .62), (7, .34, .60, .66), (4, .12, .68, .62))):
            for i in range(n):
                a = 2 * math.pi * (i + .5 * (k % 2)) / n + rn.uniform(-.12, .12)
                r_ = V(math.cos(a), math.sin(a), 0)
                L = ln * rn.uniform(.85, 1.2) * (.62 if math.sin(a) > .75 and k == 0 else 1)
                p0 = r_ * r0 + V(0, 0, z0)
                b.tube([p0 - r_ * .1, p0 + r_ * L * .35 + V(0, -.05 - wind * .2, L * .45), p0 + r_ * L * .55 + V(0, -.18 - wind * .5, L)], [.20, .15, .012], 'F_hair2' if (i + k) % 2 else 'F_hair', 8, 7)
        return
    # locks: strands from the crown, fringe kept short so the eyes stay free. wind > 0 lifts them
    for g, long, h in [(8, .62, 1), (30, .50, 0), (52, .30, 1), (72, .24, 0), (90, .33, 1), (107, .22, 0), (126, .30, 1), (148, .54, 0), (170, .66, 1), (188, .74, 0), (206, .80, 1), (228, .84, 0), (250, .88, 1), (270, .92, 0),
                       (290, .88, 1), (312, .84, 0), (334, .80, 1), (352, .72, 0)]:
        a = math.radians(g)
        r_, s_ = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        sw = rn.uniform(-.16, .16) if g < 180 else rn.uniform(-.07, .07)
        long *= rn.uniform(.92, 1.08)
        out = .05 if 40 < g < 140 else rn.uniform(0, .05)
        f = wind * (.5 + .5 * rn.uniform())
        up = V(0, -f * .25, f * .55)
        path = [r_ * .08 + V(0, 0, .74), r_ * .40 + V(0, 0, .72) + s_ * sw * .5, r_ * (.64 + out) + V(0, 0, .50) + s_ * sw + up * .2,
                r_ * (.70 + out + f * .25) + V(0, 0, .50 - long * .55) + s_ * sw * 1.4 + up * .7, r_ * (.685 + out + f * .5) + V(0, 0, .5 - long) + s_ * sw * 1.1 + up * 1.35]
        if under:
            path[:3] = [r_ * .56 + V(0, 0, .42), r_ * .60 + V(0, 0, .36) + s_ * sw * .5, r_ * (.62 + out) + V(0, 0, .28) + s_ * sw]
            path[3][2], path[4][2] = min(path[3][2], .16), min(path[4][2], .10)
        b.tube(path, [(.05, .05), (.12, .07), (.145, .075), (.135, .07), (.07, .035)], 'F_hair2' if h else 'F_hair', 16, profile=prof, up=tuple(r_ + V(0, 0, .35)))
