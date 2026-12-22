# shapes.py - small modelling kit (Blender bpy + numpy) used by character.py, props.py and your own props.
# Axes: x = right, +y = FRONT (towards the camera at az=0), z = up. Units: Roblox studs.
import math
import bpy
import bmesh
import numpy as np

D = math.pi / 180
V = lambda *a: np.array(a, float)


def norm(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def rot(axis, a):
    """rotation matrix, angle in radians"""
    c, s = math.cos(a), math.sin(a)
    if axis == 'x':
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 'y':
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def euler(d=(0, 0, 0)):
    """(x, y, z) in degrees -> matrix"""
    return rot('z', d[2] * D) @ rot('y', d[1] * D) @ rot('x', d[0] * D)


def spline(pts, n):
    """Catmull-Rom curve through pts, n samples"""
    p = np.asarray(pts, float)
    if len(p) == 2:
        t = np.linspace(0, 1, n)[:, None]
        return p[0] * (1 - t) + p[1] * t
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for t in np.linspace(0, len(p) - 1, n):
        i = min(int(t), len(p) - 2)
        f = t - i
        a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
        out.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(out)


def interp(keys, t):
    k = np.asarray(keys, float)
    return np.interp(t, np.linspace(0, 1, len(k)), k)


_G = np.random.RandomState(7).rand(32, 32, 32)


def noise(p, f=1.0, off=0.0):
    """smooth 3D noise, -1..1"""
    q = np.asarray(p, float) * f + off + 100.0
    i = np.floor(q).astype(int)
    u = q - i
    u = u * u * (3 - 2 * u)
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[..., 0] if dx else 1 - u[..., 0]) * (u[..., 1] if dy else 1 - u[..., 1]) * (u[..., 2] if dz else 1 - u[..., 2])
                r = r + w * _G[(i[..., 0] + dx) % 32, (i[..., 1] + dy) % 32, (i[..., 2] + dz) % 32]
    return r * 2 - 1


class _At:
    def __init__(self, b, t):
        self.b, self.t = b, t

    def __enter__(self):
        self.b.T.append(self.t)

    def __exit__(self, *a):
        self.b.T.pop()


class Builder:
    """collects parts into ONE mesh. Transforms nest:  with b.at(pos, R, scale): b.box(...)"""

    def __init__(self, name, angle=50):
        self.name, self.angle = name, angle
        self.v, self.f, self.m, self.mats, self.T, self.n = [], [], [], [], [], 0

    def at(self, pos=(0, 0, 0), R=None, s=1.0):
        R = np.eye(3) if R is None else R
        s, pos = np.asarray(s, float), V(*pos)
        return _At(self, lambda p: (p * s) @ R.T + pos)

    def add(self, pts, faces, mat):
        pts = np.asarray(pts, float).reshape(-1, 3)
        for t in reversed(self.T):
            pts = t(pts)
        if mat not in self.mats:
            self.mats.append(mat)
        k = self.mats.index(mat)
        self.v.append(pts)
        self.f += [[i + self.n for i in f] for f in faces]
        self.m += [k] * len(faces)
        self.n += len(pts)

    def grid(self, P, mat, close_u=False, close_v=False, flip=False):
        """grid P[i, j, 3] -> quads. Normal = d/di x d/dj, flip=True turns it round"""
        a, b = P.shape[:2]
        F = []
        for i in range(a - (0 if close_u else 1)):
            for j in range(b - (0 if close_v else 1)):
                q = [i * b + j, ((i + 1) % a) * b + j, ((i + 1) % a) * b + (j + 1) % b, i * b + (j + 1) % b]
                F.append(q[::-1] if flip else q)
        self.add(P.reshape(-1, 3), F, mat)

    def box(self, mat, size, hard=5, seg=10, wobble=0.0, top=1.0, bottom=1.0, freq=2.2):
        """soft box (superellipsoid). hard 2 = ball, 5 = pillow, 9+ = crisp box. wobble = cloth folds. top/bottom taper."""
        e = 2.0 / hard
        a = np.linspace(-math.pi, math.pi, seg * 4, endpoint=False)
        t = np.linspace(-math.pi / 2, math.pi / 2, seg * 2 + 1)
        pw = lambda x: np.sign(x) * np.abs(x) ** e
        X, Y = pw(np.cos(t))[:, None] * pw(np.cos(a))[None], pw(np.cos(t))[:, None] * pw(np.sin(a))[None]
        Z = np.repeat(pw(np.sin(t))[:, None], len(a), 1)
        k = bottom + (top - bottom) * (Z * .5 + .5)
        P = np.stack([X * k * size[0] / 2, Y * k * size[1] / 2, Z * size[2] / 2], -1)
        if wobble:
            q = P * V(.6, .6, 1.6)
            P = P + norm(P * V(1, 1, .25)) * (wobble * (noise(q, freq, 3.1) + .5 * noise(q, freq * 2.1, 9)))[..., None]
        self.grid(P, mat, close_v=True, flip=True)

    def tube(self, path, r, mat, n=8, sides=6, profile=None, up=None, raw=False, closed=False):
        """tube along a path. r = number, list along the path, or list of (width, height). raw=True: use points as they are"""
        P = np.asarray(path, float) if raw else spline(path, n)
        n = len(P)
        t = np.linspace(0, 1, n)
        tg = norm(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else norm(np.gradient(P, axis=0))
        u0 = V(*(up if up is not None else (0, 0, 1)))
        if up is None and abs(tg[0] @ u0) > .9:
            u0 = V(0, 1, 0)
        N, u = [], u0
        for i in range(n):
            u = u0 if up is not None else u
            u = norm(u - tg[i] * (u @ tg[i]))
            N.append(u)
        N = np.array(N)
        B = np.cross(tg, N)
        if profile is None:
            a = np.linspace(0, 2 * math.pi, sides, endpoint=False)
            profile = np.stack([np.cos(a), np.sin(a)], 1)
        profile = np.asarray(profile, float)
        if np.sum(profile[:, 0] * np.roll(profile[:, 1], -1) - np.roll(profile[:, 0], -1) * profile[:, 1]) < 0:
            profile = profile[::-1]
        rr = np.asarray(r, float)
        if rr.ndim == 2:
            R = np.stack([interp(rr[:, 0], t), interp(rr[:, 1], t)], 1)
        else:
            w = interp(rr if rr.ndim else [rr, rr], t)
            R = np.stack([w, w], 1)
        G = P[:, None] + (profile[None, :, 0] * R[:, :1])[..., None] * B[:, None] + (profile[None, :, 1] * R[:, 1:])[..., None] * N[:, None]
        self.grid(G, mat, close_u=closed, close_v=True)
        if not closed:
            m = len(profile)
            for i, fl in ((0, False), (n - 1, True)):
                F = [[m, k, (k + 1) % m] for k in range(m)]
                self.add(np.vstack([G[i], P[i]]), [f[::-1] if fl else f for f in F], mat)

    def ring(self, r, z, thick, mat, n=20):
        """horizontal ring"""
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        self.tube(np.stack([np.cos(a) * r, np.sin(a) * r, np.full(n, float(z))], 1), thick, mat, raw=True, closed=True)

    def lathe(self, profile, mat, n=24, a0=0, a1=2 * math.pi, form=None):
        """turned shape: profile [(radius, z), ...] from bottom to top, seen from outside"""
        full = abs(a1 - a0 - 2 * math.pi) < 1e-6
        a = np.linspace(a0, a1, n, endpoint=not full)
        pr = np.asarray(profile, float)
        k = np.ones(n) if form is None else form(a)
        G = np.stack([pr[:, :1] * np.cos(a) * k, pr[:, :1] * np.sin(a) * k, np.repeat(pr[:, 1:], n, 1)], -1)
        self.grid(G, mat, close_v=full, flip=True)

    def ball(self, pos, r, mat, n=16, m=10):
        """r = number or (x, y, z)"""
        t = np.linspace(-math.pi / 2, math.pi / 2, m + 1)
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        P = np.stack([np.cos(t)[:, None] * np.cos(a), np.cos(t)[:, None] * np.sin(a), np.repeat(np.sin(t)[:, None], n, 1)], -1)
        self.grid(P * np.broadcast_to(np.asarray(r, float), (3,)) + V(*pos), mat, close_v=True, flip=True)

    def slab(self, outline, thick, mat, center=None):
        """flat cut-out: outline [(x, z), ...], star-shaped around center, thickness along y"""
        p = np.asarray(outline, float)
        n = len(p)
        if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) > 0:
            p = p[::-1]
        c = p.mean(0) if center is None else np.asarray(center, float)
        L = lambda y: np.stack([p[:, 0], np.full(n, y), p[:, 1]], 1)
        for y, fl in ((thick / 2, False), (-thick / 2, True)):
            F = [[n, i, (i + 1) % n] for i in range(n)]
            self.add(np.vstack([L(y), [c[0], y, c[1]]]), [f[::-1] if fl else f for f in F], mat)
        self.grid(np.stack([L(thick / 2), L(-thick / 2)]), mat, close_v=True, flip=True)

    def object(self, coll):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(np.vstack(self.v).tolist(), [], self.f)
        for m in self.mats:
            me.materials.append(bpy.data.materials[m])
        me.polygons.foreach_set('material_index', self.m)
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0012)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.0008)
        w = math.radians(self.angle)
        for e in bm.edges:
            e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > w)
        for f in bm.faces:
            f.smooth = True
        bm.to_mesh(me)
        bm.free()
        return ob
