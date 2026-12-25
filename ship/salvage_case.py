"""The case with something worth taking that lies in a dead ship, and her flight recorder.
blender -b -P ship/salvage_case.py  ->  game/godot/models/salvage_case.glb, salvage_log.glb"""
import bpy, os, math
from mathutils import Vector
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'game', 'godot', 'models')

def mat(n, c, rough, metal=0., glow=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if glow: b.inputs['Emission Color'].default_value = (*glow, 1); b.inputs['Emission Strength'].default_value = 2.
    return m
def box(c, s, m, bev=.006, seg=2, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if rot: o.rotation_euler = rot
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(s) * .45); b.segments = seg; b.limit_method = 'ANGLE'
    o.data.materials.append(m); return o
def tube(a, b, r, m, n=12):
    a, b = Vector(a), Vector(b); d = b - a; bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=n, location=(a + b) / 2); o = bpy.context.object
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.data.materials.append(m)
    e = o.modifiers.new('b', 'BEVEL'); e.width = r * .25; e.segments = 2; e.limit_method = 'ANGLE'; return o
def done(name):
    for o in bpy.data.objects: o.select_set(o.type == 'MESH')
    bpy.context.view_layer.objects.active = [o for o in bpy.data.objects if o.type == 'MESH'][0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o = bpy.context.object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    print(name, len(o.data.polygons), 'faces', tuple(round(x, 3) for x in o.dimensions))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + '.glb'), export_format='GLB', use_selection=True, export_apply=True)
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True)

fresh()          # the case: .72 x .42 x .36 m, ribbed shell, steel corners, two latches, a carrying handle, a beacon
shell = mat('Shell', (.23, .27, .20), .55); steel = mat('Steel', (.52, .54, .56), .32, 1.); rub = mat('Rubber', (.025, .025, .028), .8); lamp = mat('Lamp', (.1, .5, .6), .3, 0, (.25, .85, 1.)); tag = mat('Tag', (.78, .62, .12), .5)
W, D, H = .72, .42, .36; cut = .23
box((0, 0, cut / 2 + .02), (W, D, cut - .008), shell, .022, 4); box((0, 0, cut + .02 + (H - cut) / 2 - .01), (W, D, H - cut - .012), shell, .022, 4); box((0, 0, cut + .018), (W - .012, D - .012, .014), rub, .003)
for x in (-.24, -.12, 0, .12, .24):
    for z, h in ((.125, .15), (.30, .06)):
        for s in (-1, 1): box((x, s * (D / 2 + .003), z), (.03, .016, h), shell, .006)
    box((x, 0, H + .006), (.03, D - .10, .014), shell, .005)
for x in (-1, 1):
    for y in (-1, 1):
        for z in (.035, H - .012):
            box((x * (W / 2 - .026), y * (D / 2 - .026), z), (.066, .066, .046), steel, .012, 3)
        tube((x * (W / 2 - .05), y * (D / 2 - .05), 0), (x * (W / 2 - .05), y * (D / 2 - .05), .02), .022, rub)
for x in (-.18, .18):
    box((x, -D / 2 - .012, cut + .012), (.058, .014, .085), steel, .004); box((x, -D / 2 - .022, cut - .012), (.040, .012, .034), steel, .004); tube((x - .024, -D / 2 - .020, cut + .044), (x + .024, -D / 2 - .020, cut + .044), .005, steel)
for s in (-1, 1): box((s * .075, -D / 2 - .014, .20), (.018, .022, .03), steel, .004)
tube((-.075, -D / 2 - .030, .185), (-.075, -D / 2 - .030, .165), .006, steel); tube((.075, -D / 2 - .030, .185), (.075, -D / 2 - .030, .165), .006, steel); tube((-.08, -D / 2 - .030, .163), (.08, -D / 2 - .030, .163), .011, rub, 16)
for s in (-1, 1):
    for y in (-.08, .08): box((s * (W / 2 + .010), y, .22), (.018, .02, .03), steel, .004)
    tube((s * (W / 2 + .022), -.085, .20), (s * (W / 2 + .022), .085, .20), .010, rub, 16)
box((.0, -.02, H + .004), (.17, .10, .012), tag, .002); tube((.27, .13, H), (.27, .13, H + .018), .026, steel, 20); tube((.27, .13, H + .014), (.27, .13, H + .042), .018, lamp, 20)
done('salvage_case')

fresh()          # the recorder: orange, armoured, a round memory unit on a flat chassis, with its pinger
org = mat('Shell', (.80, .19, .025), .45); steel = mat('Steel', (.52, .54, .56), .32, 1.); rub = mat('Rubber', (.025, .025, .028), .8); lamp = mat('Lamp', (.6, .2, .1), .3, 0, (1., .35, .12)); wht = mat('Tag', (.86, .86, .82), .5)
box((0, 0, .035), (.52, .24, .030), steel, .006); box((.12, 0, .13), (.24, .20, .16), org, .012, 3); tube((-.20, 0, .15), (-.01, 0, .15), .092, org, 40); tube((-.225, 0, .15), (-.198, 0, .15), .062, steel, 32); tube((-.21, 0, .15), (-.196, 0, .15), .098, org, 40)
for x in (-.15, -.07): tube((x - .006, 0, .15), (x + .006, 0, .15), .0945, wht, 40)
for x in (-.21, .21):
    for y in (-.09, .09): tube((x, y, 0), (x, y, .022), .018, rub); tube((x, y, .048), (x, y, .056), .011, steel, 6)
for k in range(5): box((.03 + k * .045, -.104, .14), (.012, .012, .10), org, .003)
box((.12, 0, .212), (.13, .10, .006), wht, .001); tube((.05, .0, .25), (.19, 0, .25), .010, steel, 16); tube((.05, 0, .205), (.05, 0, .25), .008, steel); tube((.19, 0, .205), (.19, 0, .25), .008, steel)
tube((.243, 0, .13), (.275, 0, .13), .030, steel, 24); tube((.27, 0, .13), (.31, 0, .13), .020, lamp, 24)
done('salvage_log')
