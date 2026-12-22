"""blender -b --factory-startup --python render_ships.py -- OUTDIR NAMES SHOTS SAMPLES [BLEND_OUT]"""
import math
import os
import sys

import bpy
from mathutils import Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cruiser

a = sys.argv[sys.argv.index('--') + 1:] + [''] * 5
out, names, shots = a[0], (a[1] or 'LANCE,SPINE,TOWER').split(','), a[2].split(',')
for o in list(bpy.context.scene.objects):
    bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
cruiser.build(names)
sc = bpy.context.scene


def sun(name, d, e, col, ang):
    l = bpy.data.lights.new(name, 'SUN')
    l.energy, l.color, l.angle = e, col, math.radians(ang)
    o = bpy.data.objects.new(name, l)
    o.rotation_euler = V(d).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(o)


sun('Key', (-.55, .62, -.58), 5.5, (1, .95, .88), .5)
sun('PlanetShine', (.2, -.35, .9), .9, (.42, .62, 1), 40)
w = bpy.data.worlds.new('Space')
sc.world = w
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
N, L = nt.nodes.new, nt.links.new
tc, vo, mr = N('ShaderNodeTexCoord'), N('ShaderNodeTexVoronoi'), N('ShaderNodeMapRange')
vo.inputs['Scale'].default_value = 210
L(tc.outputs['Generated'], vo.inputs['Vector'])
L(vo.outputs['Distance'], mr.inputs[0])
for i, x in enumerate((.012, .042, 1.1, 0.0)):
    mr.inputs[i + 1].default_value = x
star, amb, mix, lp, wo = N('ShaderNodeBackground'), N('ShaderNodeBackground'), N('ShaderNodeMixShader'), N('ShaderNodeLightPath'), N('ShaderNodeOutputWorld')
L(mr.outputs[0], star.inputs[1])
amb.inputs[0].default_value = (.06, .08, .11, 1)
amb.inputs[1].default_value = .8
L(lp.outputs['Is Camera Ray'], mix.inputs[0])
L(amb.outputs[0], mix.inputs[1])
L(star.outputs[0], mix.inputs[2])
L(mix.outputs[0], wo.inputs[0])

cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_end = 5000
sc.render.engine = 'CYCLES'
p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = 'OPTIX'
p.get_devices()
for d in p.devices:
    d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'
sc.cycles.samples = int(a[3] or 48)
sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = .45
SH = {  # direction from target, target, lens or ortho scale, res
    'hero': ((255, -235, 105), (4, 0, 0), 42, (1600, 900)),
    'aft': ((-265, -200, 90), (-14, 0, 0), 42, (1600, 900)),
    'side': ((0, -600, 0), (0, 0, 0), -325, (1600, 760)),
    'front': ((600, 0, 0), (0, 0, 0), -165, (760, 760)),
    'close': ((95, -80, 48), (38, 0, 10), 38, (1600, 900)),
}
roots = {n: i for i, (n, _) in enumerate(cruiser.CONCEPTS)}
for n in names:
    for m in names:
        bpy.data.collections['CRU_' + m].hide_render = m != n
    off = V((0, roots[n] * 190, 0))
    for s in shots:
        if not s:
            continue
        d, t, l, r = SH[s]
        cam.location = V(d) + off + (V(t) if l < 0 else V((0, 0, 0)))
        cam.rotation_euler = (V(t) + off - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.type = 'ORTHO' if l < 0 else 'PERSP'
        if l < 0:
            cam.data.ortho_scale = -l
        else:
            cam.data.lens = l
        sc.render.resolution_x, sc.render.resolution_y = r
        sc.render.filepath = os.path.join(out, f'{n.lower()}_{s}.png')
        bpy.ops.render.render(write_still=True)
dg = bpy.context.evaluated_depsgraph_get()
for n in names:
    c = bpy.data.collections['CRU_' + n]
    c.hide_render = False
    ms = [o for o in c.objects if o.type == 'MESH']
    print('INFO', n, 'own tris', sum(len(o.evaluated_get(dg).to_mesh().loop_triangles) for o in ms), 'objs', len(ms),
          'turrets', sum(o.instance_type == 'COLLECTION' for o in c.objects),
          'x', round(min((o.matrix_world @ V(b)).x for o in ms for b in o.bound_box)), round(max((o.matrix_world @ V(b)).x for o in ms for b in o.bound_box)))
if a[4]:
    bpy.ops.wm.save_as_mainfile(filepath=a[4])
