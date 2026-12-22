"""blender -b --factory-startup --python render_titan.py -- OUTDIR SHOTS SAMPLES [BLEND_OUT]"""
import math
import os
import sys
import time

import bpy
from mathutils import Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import titan

a = sys.argv[sys.argv.index('--') + 1:] + [''] * 4
out, shots = a[0], a[1].split(',')
for o in list(bpy.context.scene.objects):
    bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
t0 = time.time()
coll, ntiles = titan.build()
sc = bpy.context.scene
print('INFO build', round(time.time() - t0, 1), 's tiles', ntiles)

# escorts at true scale
esc = kit.reset_collection('ESCORTS')


def ship(n, loc, yaw=0, roll=0):
    o = bpy.data.objects.new('ESC_' + n, None)
    o.instance_type, o.instance_collection = 'COLLECTION', bpy.data.collections['CRU_' + n]
    o.location = loc
    o.rotation_euler = (math.radians(roll), 0, math.radians(yaw))
    esc.objects.link(o)


ship('SPINE', (1250, -1080, -20), 8)
ship('LANCE', (2700, -1500, 330), 4, 15)
ship('TOWER', (300, -1750, -420), -5, -8)
ship('LANCE', (-900, -2100, 600), 3)
ship('SPINE', (3900, -1300, -250), 6)

stage = kit.reset_collection('STAGE')
if 'side' not in shots:
    R = 6.371e6
    bpy.ops.mesh.primitive_uv_sphere_add(segments=512, ring_count=256, radius=R, location=(0, 0, -R - 4.0e5), rotation=(1.1, .4, 0))
    p = bpy.context.object
    p.name = 'Planet'
    bpy.ops.object.shade_smooth()
    m = kit._new_mat('PlanetMat')
    g = kit.NT(m)
    tc = g.n.new('ShaderNodeTexCoord')

    def nz(scale, det, rough, dist=0.):
        n = g.n.new('ShaderNodeTexNoise')
        g.link(tc.outputs['Generated'], n.inputs['Vector'])
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = scale, det
        n.inputs['Roughness'].default_value, n.inputs['Distortion'].default_value = rough, dist
        return n.outputs[0]
    land = g.remap(nz(7, 12, .6), .52, .55)
    base = g.mix(land, kit.rgb(.006, .022, .055), kit.rgb(.07, .065, .04))
    cl = g.math('MULTIPLY', g.remap(nz(75, 15, .66, .9), .46, .62), g.remap(nz(13, 8, .55, .6), .40, .60))
    base = g.mix(cl, base, kit.rgb(.72, .74, .77))
    lw = g.n.new('ShaderNodeLayerWeight')
    lw.inputs[0].default_value = .22
    base = g.mix(g.math('MULTIPLY', lw.outputs['Facing'], .4), base, kit.rgb(.16, .30, .55))
    g.set(g.bsdf.inputs['Base Color'], base)
    g.bsdf.inputs['Roughness'].default_value = .75
    p.data.materials.append(m)


def sun(name, d, e, col, ang):
    l = bpy.data.lights.new(name, 'SUN')
    l.energy, l.color, l.angle = e, col, math.radians(ang)
    o = bpy.data.objects.new(name, l)
    o.rotation_euler = V(d).to_track_quat('-Z', 'Y').to_euler()
    stage.objects.link(o)


sun('Key', (-.80, .28, -.52), 5.5, (1, .93, .84), .5)
sun('Fill', (.3, .8, .35), .5, (.45, .65, 1), 50)
w = bpy.data.worlds.new('Space')
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (.004, .006, .012, 1)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
stage.objects.link(cam)
sc.camera = cam
cam.data.clip_start, cam.data.clip_end = 5, 2e7
sc.render.engine = 'CYCLES'
p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = 'OPTIX'
p.get_devices()
for d in p.devices:
    d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'
sc.cycles.samples = int(a[2] or 48)
sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = .75
SH = {
    'hero': ((7300, -6000, 2700), (250, 0, -250), 42, (1920, 960)),
    'aft': ((-7000, -5200, 2300), (-600, 0, -150), 42, (1920, 960)),
    'close': ((2350, -2050, 330), (1150, -560, -20), 32, (1920, 960)),
    'bow': ((5600, -1500, 500), (2600, 0, 0), 38, (1920, 960)),
    'side': ((0, -30000, 0), (0, 0, 0), -9000, (2000, 760)),
}
for s in shots:
    loc, t, l, r = SH[s]
    cam.location = loc
    cam.rotation_euler = (V(t) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if l < 0 else 'PERSP'
    if l < 0:
        cam.data.ortho_scale = -l
    else:
        cam.data.lens = l
    sc.render.resolution_x, sc.render.resolution_y = r
    sc.render.filepath = os.path.join(out, s + '.png')
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    print('INFO', s, round(time.time() - t1, 1), 's')
own = [o for o in coll.objects if o.type == 'MESH']
dg = bpy.context.evaluated_depsgraph_get()
tri = 0
for o in own:
    m = o.evaluated_get(dg).to_mesh()
    m.calc_loop_triangles()
    tri += len(m.loop_triangles)
bx = [(o.matrix_world @ V(b)) for o in own for b in o.bound_box]
print('INFO own tris', tri, 'size', [round(max(q[i] for q in bx) - min(q[i] for q in bx)) for i in range(3)])
if a[3]:
    bpy.ops.wm.save_as_mainfile(filepath=a[3])
