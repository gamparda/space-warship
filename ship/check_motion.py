"""Gun vs house interpenetration through the elevation range, house vs base through traverse."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import turret
from mathutils.bvhtree import BVHTree
turret.build()
D = bpy.data.objects
def under(o, n):
    while o:
        if o.name == n: return True
        o = o.parent
    return False
ms = [o for o in D if o.type == 'MESH' and o.name.startswith('TUR_')]
gun = [o for o in ms if under(o, 'TUR_Pitch')]
house = [o for o in ms if under(o, 'TUR_Yaw') and o not in gun]
base = [o for o in ms if o not in gun and o not in house]
def tree(o):
    m = o.matrix_world
    return BVHTree.FromPolygons([m @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
def test(A, B, label):
    ta, tb = [(o, tree(o)) for o in A], [(o, tree(o)) for o in B]
    for a, x in ta:
        for b, y in tb:
            h = x.overlap(y)
            if h:
                p = [a.matrix_world @ a.data.polygons[i].center for i, _ in h]
                lo = [round(min(q[k] for q in p), 1) for k in range(3)]; hi = [round(max(q[k] for q in p), 1) for k in range(3)]
                print('HIT', label, a.name, b.name, len(h), lo, hi)
for deg in (-4, 0, 10, 20, 30, 40, 50):
    D['TUR_Pitch'].rotation_euler.y = -math.radians(deg); bpy.context.view_layer.update()
    test(gun, house, f'pitch{deg}')
D['TUR_Pitch'].rotation_euler.y = math.radians(4)
for deg in (0, 15, 30, 45, 90):
    D['TUR_Yaw'].rotation_euler.z = math.radians(deg); bpy.context.view_layer.update()
    test(house + gun, base, f'yaw{deg}')
print('CHECK DONE', len(gun), len(house), len(base))
