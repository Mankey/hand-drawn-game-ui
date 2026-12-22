# render.py - renders poses to raw data for ink.py (flat colour, normals + depth, light). No finished picture yet.
# blender -b --python-exit-code 1 -P render.py -- <poses.py> <raw_dir> <name,name|all> [height=900] [threads=3]
import os
import runpy
import sys
import time
import math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import numpy as np
from mathutils import Vector, Matrix
from shapes import Builder, D, euler
import character
import props
import poselib


def new_scene(threads):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.render.threads_mode, s.render.threads = 'FIXED', threads
    s.cycles.samples, s.cycles.use_adaptive_sampling, s.cycles.use_denoising = 1, False, False
    s.cycles.max_bounces, s.cycles.pixel_filter_type, s.cycles.filter_width = 0, 'BOX', .01
    s.render.film_transparent = True
    s.view_settings.view_transform = 'Raw'
    s.world = bpy.data.worlds.new('W')
    s.world.color = (0, 0, 0)
    s.render.image_settings.file_format = 'OPEN_EXR'
    s.render.image_settings.color_depth = '32'
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy, sun.data.angle = math.pi, 0
    s.collection.objects.link(sun)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    s.collection.objects.link(cam)
    s.camera = cam
    return s, sun, cam


def pass_nodes(m, color=None, image=None):
    """three emitters per material: colour, form (normal xy + depth), light. render() plugs one of them in"""
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out, e = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission')
    if image:
        t = N('ShaderNodeTexImage')
        t.image = image
        g = N('ShaderNodeGamma')                # texture is read linear, we want the painted sRGB numbers back
        g.inputs[1].default_value = 1 / 2.2
        L(t.outputs[0], g.inputs[0])
        L(g.outputs[0], e.inputs[0])
    else:
        e.inputs[0].default_value = (*[x / 255 for x in color], 1)
    geo, vt, sep, com, cd = N('ShaderNodeNewGeometry'), N('ShaderNodeVectorTransform'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeCombineXYZ'), N('ShaderNodeCameraData')
    vt.vector_type, vt.convert_from, vt.convert_to = 'NORMAL', 'WORLD', 'CAMERA'
    L(geo.outputs['Normal'], vt.inputs[0])
    L(vt.outputs[0], sep.inputs[0])
    for i, a in enumerate('XY'):
        q = N('ShaderNodeMath')
        q.operation, q.inputs[1].default_value, q.inputs[2].default_value = 'MULTIPLY_ADD', .5, .5
        L(sep.outputs[a], q.inputs[0])
        L(q.outputs[0], com.inputs[i])
    L(cd.outputs['View Z Depth'], com.inputs[2])
    e2, d = N('ShaderNodeEmission'), N('ShaderNodeBsdfDiffuse')
    L(com.outputs[0], e2.inputs[0])
    d.inputs[0].default_value = (1, 1, 1, 1)
    return m, dict(color=e, form=e2, light=d), out


def srgb(c):
    return tuple(255 * (12.92 * x if x < .0031308 else 1.055 * x ** (1 / 2.4) - .055) for x in np.clip(c[:3], 0, 1))


def load_model(path, coll, mats, height=5.5, pos=(0, 0, 0), turn=(0, 0, 0), paint=None):
    """your own model (.glb .gltf .fbx .obj .blend). Is centred, stands on z=0 and is scaled to 'height'.
    paint = {'MaterialName': (r, g, b)} replaces colours, otherwise base colour or texture of the file is used"""
    ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    if ext in ('.glb', '.gltf'):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == '.fbx':
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == '.obj':
        bpy.ops.wm.obj_import(filepath=path)
    elif ext == '.blend':
        with bpy.data.libraries.load(path) as (src, dst):
            dst.objects = src.objects
        for o in dst.objects:
            if o and o.name not in bpy.context.scene.collection.all_objects:
                bpy.context.scene.collection.objects.link(o)
    else:
        raise SystemExit('unknown model type ' + ext)
    new = [o for o in bpy.data.objects if o not in before]
    mesh = [o for o in new if o.type == 'MESH']
    if not mesh:
        raise SystemExit('no mesh in ' + path)
    for o in new:
        if o.type in ('LIGHT', 'CAMERA'):
            o.hide_render = True
    bpy.context.view_layer.update()
    P = np.array([o.matrix_world @ Vector(c) for o in mesh for c in o.bound_box])
    lo, hi = P.min(0), P.max(0)
    k = height / max(1e-6, hi[2] - lo[2])
    # usual models look towards -y, our viewer stands at +y. Files from Roblox Studio (.obj) already look the right way
    face = Matrix.Rotation(0 if ext == '.obj' else np.pi, 4, 'Z')
    M = Matrix.Translation(pos) @ Matrix(euler(turn).tolist()).to_4x4() @ face @ Matrix.Scale(k, 4) @ Matrix.Translation(Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
    for o in new:
        if o.parent is None:
            o.matrix_world = M @ o.matrix_world
    done = {}
    for o in mesh:
        if not o.material_slots:
            o.data.materials.append(bpy.data.materials.new('Plain'))
        for sl in o.material_slots:
            m = sl.material
            if m is None:
                m = sl.material = bpy.data.materials.new('Plain')
            if m.name in done:
                continue
            col, img = srgb(m.diffuse_color), None
            if m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == 'BSDF_PRINCIPLED':
                        inp = n.inputs['Base Color']
                        col = srgb(inp.default_value)
                        if inp.is_linked and inp.links[0].from_node.type == 'TEX_IMAGE':
                            img = inp.links[0].from_node.image
            if paint and m.name.split('.')[0] in paint:
                col, img = paint[m.name.split('.')[0]], None
            done[m.name] = 1
            mats['M_' + m.name] = pass_nodes(m, col, img)
    print('MODEL', os.path.basename(path), 'materials:', ', '.join(done), flush=True)


def render(s, name, raw, mats, fine, face):
    data = {}
    for kind in ('color', 'form', 'light'):
        for m, nodes, out in mats.values():
            m.node_tree.links.new(nodes[kind].outputs[0], out.inputs[0])
        f = os.path.join(raw, f'_{name}_{kind}.exr')
        s.render.filepath = f
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(f)
        a = np.zeros(im.size[0] * im.size[1] * 4, np.float32)
        im.pixels.foreach_get(a)
        data[kind] = a.reshape(im.size[1], im.size[0], 4)[::-1]
        bpy.data.images.remove(im)
        os.remove(f)
    al = data['color'][..., 3] > .5
    if not al.any():
        raise SystemExit(f'{name}: picture is empty, check camera target and distance')
    np.savez_compressed(os.path.join(raw, name + '.npz'), color=(np.clip(data['color'][..., :3], 0, 1) * 255 + .5).astype(np.uint8), alpha=al,
                        form=data['form'][..., :3].astype(np.float32), light=data['light'][..., 0].astype(np.float16), fine=np.array(fine, np.uint8).reshape(-1, 3), face=np.array(face, np.uint8))
    ys, xs = np.where(al.any(1))[0], np.where(al.any(0))[0]
    h, w = al.shape
    cut = [n for n, c in (('top', ys[0] == 0), ('bottom', ys[-1] == h - 1), ('left', xs[0] == 0), ('right', xs[-1] == w - 1)) if c]
    return cut


def fit_frame(s, cam, coll, fit):
    """zoom and shift the lens until the drawing fills this share of the frame. The viewing angle stays the same"""
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    inv, uv = cam.matrix_world.inverted(), []
    for o in coll.all_objects:
        if o.type == 'MESH':
            e = o.evaluated_get(dg)
            m = np.array(inv @ e.matrix_world)
            co = np.zeros(len(e.data.vertices) * 3, np.float32)
            e.data.vertices.foreach_get('co', co)
            q = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            uv.append(q[:, :2] / -q[:, 2:] * cam.data.lens / cam.data.sensor_width)
    uv = np.vstack(uv)
    lo, hi, big = uv.min(0), uv.max(0), max(s.render.resolution_x, s.render.resolution_y)
    k = fit * min(s.render.resolution_x / big / (hi[0] - lo[0]), s.render.resolution_y / big / (hi[1] - lo[1]))
    cam.data.lens *= k
    cam.data.shift_x, cam.data.shift_y = (lo + hi) / 2 * k


def build(name, P, raw, size, threads):
    s, sun, cam = new_scene(threads)
    colors = {**character.COLORS, **P.get('colors', {})}
    sk = colors['skin']
    colors.setdefault('face', (sk[0], sk[1], min(255, sk[2] + 2)))      # its own colour number, so ink.py can keep faces readable
    pal = {**props.COLORS, **P.get('prop_colors', {})}
    mats = {}
    for pre, T in (('F_', colors), ('P_', pal)):
        for n, c in T.items():
            mats[pre + n] = pass_nodes(bpy.data.materials.new(pre + n), c)
    coll = bpy.data.collections.new('All')
    s.collection.children.link(coll)
    for i, F in enumerate(P.get('figures', [P])):
        b = Builder(f'Figure{i}', 60)
        K = character.Body(F)
        if F.get('body', True):
            character.figure(b, K, F)
        for fn, kw in F.get('attach', []):
            props.REG[fn](b, K, **kw)
        if b.n:
            b.object(coll)
    for m in P.get('models', []):
        load_model(coll=coll, mats=mats, **{**m, 'path': os.path.join(BASE, m['path'])})
    if P.get('scene'):
        b = Builder('Scene', 40)
        for fn, kw in P['scene']:
            props.REG[fn](b, None, **kw)
        b.object(coll)
    c = {**poselib.cam(), **P.get('camera', {})}
    az, el = c['az'] * D, c['el'] * D
    r = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = Vector(c['target']) + r * c['dist']
    cam.rotation_euler = ((-r).to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(c['roll'] * D, 4, 'Z')).to_euler()
    cam.data.lens, cam.data.clip_start, cam.data.clip_end = c['lens'], .05, 500
    sun.rotation_euler = (-Vector(P.get('light', (.75, .55, .95)))).to_track_quat('-Z', 'Y').to_euler()
    s.render.resolution_x, s.render.resolution_y = int(size * c['aspect'][0]), int(size * c['aspect'][1])
    if P.get('fit'):
        fit_frame(s, cam, coll, P['fit'])
    return render(s, name, raw, mats, [colors[n] for n in character.FINE], colors['face'])


if __name__ == '__main__':
    ar = sys.argv[sys.argv.index('--') + 1:]
    BASE = os.path.dirname(os.path.abspath(ar[0]))
    sys.path.insert(0, BASE)
    runpy.run_path(ar[0])
    if ar[2] == 'list':
        print('NAMES ' + ','.join(poselib.POSES), flush=True)
        raise SystemExit(0)
    raw = os.path.abspath(ar[1])
    os.makedirs(raw, exist_ok=True)
    want = list(poselib.POSES) if ar[2] == 'all' else ar[2].split(',')
    miss = [n for n in want if n not in poselib.POSES]
    if miss:
        raise SystemExit(f'not in pose file: {miss}. Known: {list(poselib.POSES)}')
    size, threads = int(ar[3]) if len(ar) > 3 else 900, int(ar[4]) if len(ar) > 4 else 3
    for n in want:
        t = time.time()
        cut = build(n, poselib.POSES[n], raw, size, threads)
        print('POSE', n, round(time.time() - t, 1), 's', ('CUT OFF at ' + ', '.join(cut)) if cut and not poselib.POSES[n].get('full') else 'ok', flush=True)
