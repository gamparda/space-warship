"""The harbour: a 10 km spindle, a turning ring people live in, four berths wide enough for the 8 km ship's nose, tanks, radiators and lamps.
blender -b --factory-startup -P make_harbour.py -- OUT.glb     Units: metres, +Z along the spindle. Material slots: hull dark panel lamp red"""
import bpy, bmesh, math, random, sys
from mathutils import Matrix, Vector
OUT = sys.argv[sys.argv.index('--') + 1]; R = random.Random(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
M = {n: bpy.data.materials.new(n) for n in ('hull', 'dark', 'panel', 'lamp', 'red')}; SL = list(M)
def obj(name):
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for n in SL: me.materials.append(M[n])
    return o, bmesh.new()
def box(b, m, s, mat, bev=0):
    r = bmesh.ops.create_cube(b, size=1, matrix=m @ Matrix.Diagonal((*s, 1)))
    fs = {f for v in r['verts'] for f in v.link_faces}
    if bev: 
        e = {e for f in fs for e in f.edges}; q = bmesh.ops.bevel(b, geom=list(e), offset=bev, segments=1, affect='EDGES'); fs = set(q['faces']) | {f for f in fs if f.is_valid}
    for f in fs: f.material_index = SL.index(mat)
def cyl(b, m, r1, r2, h, n, mat, cap=True):
    r = bmesh.ops.create_cone(b, segments=n, radius1=r1, radius2=r2, depth=h, cap_ends=cap, matrix=m)
    for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = SL.index(mat); f.smooth = n > 16 and abs(f.normal.z) < .9
T = Matrix.Translation; RZ = lambda a: Matrix.Rotation(a, 4, 'Z'); RX = lambda a: Matrix.Rotation(a, 4, 'X'); RY = lambda a: Matrix.Rotation(a, 4, 'Y')
def rail(b, p, q, w, mat): p, q = Vector(p), Vector(q); d = q - p; box(b, T((p + q) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), (w, w, d.length), mat)

# ---- the spindle, which does not turn
o, b = obj('spindle'); z = -4600.
prof = [(300, 380, 260, 'dark'), (420, 420, 900, 'hull'), (300, 300, 160, 'dark'), (560, 560, 700, 'hull'), (560, 420, 220, 'hull'), (330, 330, 1700, 'dark'), (470, 620, 260, 'hull'), (620, 620, 900, 'hull'), (620, 470, 260, 'hull'), (330, 330, 1500, 'dark'), (420, 520, 200, 'hull'), (520, 520, 800, 'hull'), (520, 260, 380, 'hull'), (180, 120, 700, 'dark')]
for r1, r2, h, mat in prof:
    cyl(b, T((0, 0, z + h / 2)), r1, r2, h, 40, mat)
    if mat == 'hull' and h > 600:
        for k in range(int(h // 130)):                       # ribs, lit decks and boxes round the drums
            zz = z + 65 + k * 130; cyl(b, T((0, 0, zz)), r1 + 14, r1 + 14, 22, 40, 'dark')
            for i in range(24):
                if R.random() < .55: a = i * math.tau / 24; box(b, RZ(a) @ T((r1 + 8, 0, zz + 60)), (30, R.uniform(40, 110), R.uniform(30, 80)), R.choice(['hull', 'dark', 'hull', 'lamp'] if R.random() < .35 else ['hull', 'dark']))
    elif h > 1000:
        for i in range(6):                                   # the open truss between the drums, tanks inside it
            a = i * math.tau / 6; c, s = math.cos(a) * 470, math.sin(a) * 470; rail(b, (c, s, z), (c, s, z + h), 34, 'hull'); a2 = a + math.tau / 6; c2, s2 = math.cos(a2) * 470, math.sin(a2) * 470
            n = int(h // 210)
            for k in range(n): z0, z1 = z + h * k / n, z + h * (k + 1) / n; rail(b, (c, s, z0), (c2, s2, z1), 16, 'dark'); rail(b, (c, s, z1), (c2, s2, z1), 16, 'dark')
        for k in range(int(h // 330)):
            for i in range(3): a = i * math.tau / 3 + k; cyl(b, RZ(a) @ T((395, 0, z + 200 + k * 330)), 95, 95, 250, 20, 'panel' if (k + i) % 3 else 'hull')
    z += h
TOP = z
for k in range(5): cyl(b, T((0, 0, TOP + 60 + k * 110)), 120 - k * 20, 105 - k * 20, 100, 16, 'dark')
rail(b, (0, 0, TOP), (0, 0, TOP + 1300), 12, 'hull'); box(b, T((0, 0, TOP + 1310)), (40, 40, 40), 'red')
for i in range(4):                                           # radiators and solar wings at the stern
    a = i * math.tau / 4 + math.pi / 4
    for k in range(7): box(b, RZ(a) @ T((640 + k * 330, 0, -3900)), (310, 14, 1150), 'panel'); 
    rail(b, (math.cos(a) * 380, math.sin(a) * 380, -3900), (math.cos(a) * 2850, math.sin(a) * 2850, -3900), 40, 'hull'); box(b, RZ(a) @ T((2870, 0, -3900)), (36, 36, 36), 'red')
# ---- berths: arms with a gantry frame, lit from inside
for i in range(4):
    a = i * math.tau / 4; m = RZ(a) @ T((0, 0, 3250))
    for s in (-1, 1):
        for d in (0, 180): rail(b, m @ Vector((420, s * 240, d - 90)), m @ Vector((2500, s * 240, d - 90)), 46, 'hull')
        for k in range(10): p = 420 + k * 208; rail(b, m @ Vector((p, s * 240, -90)), m @ Vector((p + 208, s * 240, 90)), 18, 'dark')
    for k in range(8): box(b, m @ T((560 + k * 260, 0, -90)), (70, 440, 26), 'dark')
    x = 2500; W = 900
    for s in (-1, 1):
        box(b, m @ T((x + 900, s * W, 0)), (1900, 150, 330), 'hull', 24); box(b, m @ T((x + 900, s * (W - 84), 0)), (1700, 12, 60), 'lamp')
        for k in range(9): box(b, m @ T((x + 60 + k * 210, s * (W - 110), R.choice([-90, 90]))), (110, 90, 70), 'dark'); box(b, m @ T((x + 60 + k * 210, s * (W + 95), R.uniform(-80, 80))), (120, 60, 90), R.choice(['hull', 'dark', 'panel']))
        box(b, m @ T((x + 1880, s * W, 0)), (50, 60, 60), 'red')
    box(b, m @ T((x, 0, 0)), (260, 1950, 420), 'hull', 30)
    for k in range(12): box(b, m @ T((x + 134, -820 + k * 149, R.uniform(-120, 120))), (14, 90, 26), 'lamp')
    box(b, m @ T((x - 160, 0, 170)), (240, 700, 220), 'dark', 20); box(b, m @ T((x - 160, 0, 330)), (160, 420, 110), 'hull', 14)
    for k in range(6): box(b, m @ T((x - 60 + 4, -300 + k * 120, 345)), (60, 70, 16), 'lamp')
b.to_mesh(o.data); b.free()
# ---- the ring, 3.2 km across the hub; half a turn in a minute gives a third of a g at the rim
o, b = obj('ring'); N = 72; RR = 3200.; H = 360.; W = 300.
def ringpt(a, r, z): return Vector((math.cos(a) * r, math.sin(a) * r, z))
sect = [(-W / 2, -H / 2), (-W / 2 - 40, -H / 4), (-W / 2 - 40, H / 4), (-W / 2, H / 2), (W / 2, H / 2), (W / 2 + 60, H / 4), (W / 2 + 60, -H / 4), (W / 2, -H / 2)]
rows = [[b.verts.new(ringpt(i * math.tau / N, RR + r, z)) for r, z in sect] for i in range(N)]
for i in range(N):
    for j in range(8): f = b.faces.new((rows[i][j], rows[(i + 1) % N][j], rows[(i + 1) % N][(j + 1) % 8], rows[i][(j + 1) % 8])); f.material_index = SL.index('dark' if j in (0, 2) else 'hull')
for i in range(N * 2):
    a = i * math.tau / N / 2; m = RZ(a)
    box(b, m @ T((RR + W / 2 + 66, 0, 0)), (24, 34, H * .62), 'dark')
    if R.random() < .8: box(b, m @ T((RR - W / 2 - 44, R.uniform(-20, 20), R.uniform(-60, 60))), (12, 84, R.choice([14, 30, 44])), 'lamp')
    for s in (-1, 1):
        if R.random() < .6: box(b, m @ T((RR + R.uniform(-90, 90), 0, s * (H / 2 + 16))), (R.uniform(50, 130), R.uniform(50, 120), R.uniform(20, 60)), R.choice(['hull', 'dark', 'panel']))
        if i % 3 == 0: box(b, m @ T((RR, 60, s * (H / 2 + 4))), (150, 12, 10), 'lamp')
for i in range(6):
    a = i * math.tau / 6; m = RZ(a) @ T((1900, 0, 0)) @ RY(math.pi / 2); cyl(b, m, 74, 74, 2300, 14, 'hull')
    for k in range(9): cyl(b, RZ(a) @ T((900 + k * 250, 0, 0)) @ RY(math.pi / 2), 92, 92, 40, 14, 'dark')
    for s in (-1, 1): rail(b, ringpt(a + s * .5, RR - 170, 0), ringpt(a, 1500, 0), 20, 'dark')
cyl(b, T((0, 0, 0)), 860, 860, 420, 48, 'hull'); cyl(b, T((0, 0, 0)), 900, 900, 90, 48, 'dark'); cyl(b, T((0, 0, 250)), 860, 700, 80, 48, 'dark'); cyl(b, T((0, 0, -250)), 700, 860, 80, 48, 'dark')
for i in range(36): box(b, RZ(i * math.tau / 36) @ T((866, 0, 120)), (14, 70, 34), 'lamp')
b.to_mesh(o.data); b.free()
for o in bpy.data.objects: print('HARBOUR', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=True, export_texcoords=False, export_animations=False)
