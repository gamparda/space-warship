"""Background render. blender -b --factory-startup --python render.py -- OUTDIR [shots] [samples] [w] [h] [yaw] [pitch] [blend_out]"""
import math
import os
import sys

import bpy
from mathutils import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import turret

a = sys.argv[sys.argv.index('--') + 1:] + [''] * 8
out = a[0]
shots = (a[1] or 'hero').split(',')
SHOTS = {  # camera, target, lens
    'hero': ((42, -37, 15), (9.3, 0, 3.9), 50),
    'aim': ((44, -40, 9), (6, -2, 9.5), 42),
    'side': ((7.5, -62, 6), (7.5, 0, 4.6), 60),
    'rear': ((-27, -20, 15), (-2, 0, 4), 50),
    'top': ((9, -20, 48), (7, 0, 3), 50),
    'door': ((-9, -21, 7.2), (-3.4, -5, 4.9), 50),
    'front': ((23, -14, 5.2), (3.5, -1.5, 4.8), 45),
    'muzzle': ((31, -8, 7.5), (22, -2, 5.1), 50),
}


def setup():
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.name in ('Cube', 'Light', 'Camera'):
            bpy.data.objects.remove(o)
    c = bpy.data.collections.new('SHIP_Stage')
    sc.collection.children.link(c)

    def sun(name, rot, e, col, ang):
        l = bpy.data.lights.new(name, 'SUN')
        l.energy, l.color, l.angle = e, col, math.radians(ang)
        o = bpy.data.objects.new(name, l)
        o.rotation_euler = [math.radians(x) for x in rot]
        c.objects.link(o)
    sun('Key', (48, 0, 62), 5.5, (1, .95, .88), .6)
    sun('Rim', (68, 0, 205), 1.6, (.55, .72, 1), 4)
    w = sc.world or bpy.data.worlds.new('W')
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (.05, .065, .09, 1)
    bg.inputs[1].default_value = .75
    nt = w.node_tree
    lp, mx, b2 = (nt.nodes.new(k) for k in ('ShaderNodeLightPath', 'ShaderNodeMixShader', 'ShaderNodeBackground'))
    b2.inputs[0].default_value = (.004, .005, .008, 1)
    wo = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
    nt.links.new(bg.outputs[0], mx.inputs[1])
    nt.links.new(b2.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], wo.inputs[0])
    # deck the turret stands on
    import kit
    from mathutils import Matrix
    M = turret.kit.make_materials()
    M['deck'] = kit.painted('STAGE_Deck', (.022, .025, .028, 1), .25, .8, .25, .4)
    K = kit.Kit(c, M, 3)
    K.box('D', 'hull', (0, 0, -.6), (200, 200, 1))
    e = kit.empty('Deck', c, (0, 0, 0))
    for i in range(-5, 7):
        for j in range(-5, 6):
            q = [(i * 20 + x, j * 20 + y, -.1) for x, y in ((-10, -10), (10, -10), (10, 10), (-10, 10))]
            K.plates('D', q, (i * 20, j * 20, -5), 'deck', .1, .08, (4, 9), extras=.0, bolts=.0, cut=.1)
    # 1.8 m crew figures for scale
    for x, y in ((8.9, -8.6), (-3.0, -7.6)):
        z = .55 if x > 0 else 4.12
        K.cyl('D', 'white', (x, y, z + .8), (x, y, z + 1.45), .2, .24, 16)
        for d in (-.1, .1):
            K.cyl('D', 'white', (x + d, y, z), (x + d, y, z + .85), .09, .1, 12)
            K.cyl('D', 'white', (x + d * 3, y, z + .75), (x + d * 2.6, y, z + 1.4), .06, .08, 12)
        K.cyl('D', 'white', (x, y, z + 1.44), (x, y, z + 1.52), .1, .15, 16)
        K.cyl('D', 'white', (x, y, z + 1.52), (x, y, z + 1.7), .15, .15, 16)
        K.cyl('D', 'accent', (x, y, z + 1.7), (x, y, z + 1.79), .15, .08, 16)
    K.finish({'D': e}, 'STAGE')


turret.build()
if a[7]:
    bpy.ops.wm.save_as_mainfile(filepath=a[7])
setup()
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = 'OPTIX'
p.get_devices()
for d in p.devices:
    d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'
sc.cycles.samples = int(a[2] or 96)
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = int(a[3] or 1280), int(a[4] or 720)
sc.view_settings.view_transform = 'AgX'
for look in ('AgX - Medium High Contrast', 'Medium High Contrast'):
    try:
        sc.view_settings.look = look
        break
    except TypeError:
        pass
sc.view_settings.exposure = .35
bpy.data.objects['TUR_Yaw'].rotation_euler.z = math.radians(float(a[5] or 0))
bpy.data.objects['TUR_Pitch'].rotation_euler.y = -math.radians(float(a[6] or 0))
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_end = 1000
for s in shots:
    loc, tgt, lens = SHOTS[s]
    cam.location = loc
    cam.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    sc.render.filepath = os.path.join(out, s + '.png')
    bpy.ops.render.render(write_still=True)
dg = bpy.context.evaluated_depsgraph_get()
tri = sum(len(o.evaluated_get(dg).to_mesh().loop_triangles) for o in bpy.data.collections['SHIP_Turret'].objects if o.type == 'MESH')
print('TRIS', tri)
