"""Look at the GLBs through Blender. usage:
 chars_render.py out.png id[:clip@frac][:hide+obj,..][:yaw] ...  options: --size WxH --cam game|front|face --row dx --samples n --strip clip,clip --n frames"""
import sys, os, math, argparse, bpy, numpy as np
from mathutils import Vector, Matrix
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'chars')
a = argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('items', nargs='+'); a.add_argument('--size', default='900x600'); a.add_argument('--cam', default='game'); a.add_argument('--dx', type=float, default=1.0)
a.add_argument('--samples', type=int, default=24); a.add_argument('--strip', default=''); a.add_argument('--n', type=int, default=8); a.add_argument('--scale', type=float, default=0); a.add_argument('--ty', type=float, default=-1); a.add_argument('--az', type=float, default=38); a.add_argument('--el', type=float, default=36); a.add_argument('--show', default='outfit_hoodie'); a.add_argument('--yaw', type=float, default=0); a.add_argument('--cols', type=int, default=0); a.add_argument('--bg', default='2f7f7a'); a = a.parse_args()
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def load(id):
    b = set(bpy.data.objects); ac = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=os.path.join(D, id + '.glb')); new = [o for o in bpy.data.objects if o not in b]
    return new, {x.name.split('.')[0]: x for x in bpy.data.actions if x not in ac}
def face():
    """Stand-in for the live face the game draws."""
    from PIL import Image, ImageDraw; f = os.path.join(bpy.app.tempdir or '/tmp', 'face.png'); i = Image.new('RGB', (256, 256), (16, 40, 46)); d = ImageDraw.Draw(i); c = (159, 224, 196)
    for x in (72, 184): d.rounded_rectangle((x - 20, 70, x + 20, 140), 18, fill=c)
    d.chord((88, 130, 168, 208), 0, 180, fill=c); i.save(f); return bpy.data.images.load(f)
def mats():
    for m in bpy.data.materials:
        if m.get('ok') or not m.node_tree: continue
        m['ok'] = 1; t = m.node_tree; p = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not p: continue
        if m.name.startswith('screen'):
            i = t.nodes.new('ShaderNodeTexImage'); i.image = face(); t.links.new(i.outputs[0], p.inputs['Base Color']); t.links.new(i.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .9; continue
        if 'glow' in m.name: p.inputs['Emission Strength'].default_value = 1.3; continue
        c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'COLOR_0' if any('COLOR_0' in x.color_attributes for x in bpy.data.meshes) else 'Color'
        t.links.new(c.outputs[0], p.inputs['Base Color'])
        if 'glass' in m.name: t.links.new(c.outputs[1], p.inputs['Alpha'])
        
def setclip(new, acts, clip, fr):
    for o in new:
        if o.animation_data:
            for tr in o.animation_data.nla_tracks: tr.mute = True
            if clip in acts:
                o.animation_data.action = acts[clip]
                try: o.animation_data.action_slot = acts[clip].slots[0]
                except Exception as e: print(e)
def bake_pose(new, acts, clip, fr, T, yaw, show):
    """Freeze evaluated meshes, so many poses can share one render."""
    if clip: setclip(new, acts, clip, fr); r = acts[clip].frame_range; f = r[0] + (r[1] - r[0]) * fr; sc.frame_set(int(f), subframe=f % 1)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); R = Matrix.Translation(T) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
    for o in new:
        if o.type != 'MESH' or o.name.split('.')[0].startswith('Icosphere'): continue
        n = o.name.split('.')[0]
        if (n.startswith('outfit_') or n.startswith('prop_')) and n not in show.split(','): continue
        m = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); q = bpy.data.objects.new('B', m); q.matrix_world = R @ o.matrix_world; frozen.append(q)
shows = []; frozen = []; cams = []; rx = Vector((math.cos(math.radians(a.az)), math.sin(math.radians(a.az)), 0)); items = []
if a.strip:
    id = a.items[0]; new, acts = load(id); mats(); rows = a.strip.split(',')
    for j, c in enumerate(rows):
        for i in range(a.n): items.append((new, acts, c, i / a.n, i, j))
    cols = a.n
else:
    for i, it in enumerate(a.items):
        q = it.split(':'); shows.append(q[2] if len(q) > 2 else a.show); new, acts = load(q[0]); mats(); c, f = (q[1].split('@') + ['0'])[:2] if len(q) > 1 and q[1] else ('idle' if 'idle' in acts else '', 0)
        items.append((new, acts, c, float(f), i % (a.cols or 99), i // (a.cols or 99)))
up = Vector((0, 0, 1)); dy = a.scale or 1.25; cz = math.sin(math.radians(a.el)); back = Vector((-rx.y * -1, rx.x, 0)); back = Vector((-math.sin(math.radians(a.az)), math.cos(math.radians(a.az)), 0))
right = Vector((math.cos(math.radians(a.az)), math.sin(math.radians(a.az)), 0)); mc = max(i[4] for i in items); mr = max(i[5] for i in items)
for k, (new, acts, c, f, i, j) in enumerate(items): bake_pose(new, acts, c, f, right * (i - mc / 2) * a.dx + (back * (-(j - mr / 2) * dy / max(cz, .2)) if a.el > 8 else up * 0), a.yaw, shows[k] if shows else a.show)
for o in list(bpy.data.objects):
    if o not in frozen: bpy.data.objects.remove(o)
for o in frozen: sc.collection.objects.link(o)
def hx(h): return tuple((int(h[i:i+2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
fl = bpy.data.meshes.new('f'); fl.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)]); fo = bpy.data.objects.new('f', fl); sc.collection.objects.link(fo); fm = bpy.data.materials.new('f'); fm.use_nodes = True; b = fm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = hx(a.bg); b.inputs['Roughness'].default_value = .8; fl.materials.append(fm)
fw = Vector((math.sin(math.radians(a.az)), -math.cos(math.radians(a.az)), 0)) * math.cos(math.radians(a.el)) + up * math.sin(math.radians(a.el))
W, H = map(int, a.size.split('x')); cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
ty = a.ty if a.ty >= 0 else .5; co.location = up * ty + fw * 20; co.rotation_euler = fw.to_track_quat('Z', 'Y').to_euler(); cd.ortho_scale = max(W / H * dy * (mr + 1), (mc + 1) * a.dx) * max(1, H / W) if a.scale or mr else max((mc + 1) * a.dx * 1.05, 1.4 * W / H)
cd.clip_end = 100
def area(p, e, c, s):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = c; l.size = s; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = Vector(p).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o)
sn = bpy.data.lights.new('s', 'SUN'); sn.energy = 3.0; sn.color = (1, .84, .64); sn.angle = .25; so = bpy.data.objects.new('s', sn); so.rotation_euler = (Vector((-.5, -.75, 1.1))).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(so)
s2 = bpy.data.lights.new('s', 'SUN'); s2.energy = 1.4; s2.color = (.45, .85, .95); s2.angle = .6; so = bpy.data.objects.new('s2', s2); so.rotation_euler = (Vector((1, .9, .6))).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(so)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; sc.world = w
sc.render.engine = 'CYCLES'; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = os.path.abspath(a.out); sc.render.image_settings.file_format = 'JPEG' if a.out.endswith('jpg') else 'PNG'
bpy.ops.render.render(write_still=True)
