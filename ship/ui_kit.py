"""The parts the screens are built of: frames, keys, sockets and rings, modelled and rendered from above.   blender -b --factory-startup -P ship/ui_kit.py -- OUT [names]
Every part is a stack of outlines (how far in, how high, which stuff), so an edge is a real chamfer that catches the light. Afterwards the stretch between the corners is made even, so that the game can pull it to any size."""
import bpy, math, sys, os
import numpy as np
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; ONLY = A[1:]; os.makedirs(OUT, exist_ok=True); U = .01; R2 = 2 - math.sqrt(2)
S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S.render.engine = 'CYCLES'; S.cycles.samples = 96; S.cycles.use_denoising = True; S.render.film_transparent = True; S.view_settings.view_transform = 'Standard'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.color_depth = '16'
try:
    P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'OPTIX'; P.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in P.devices]; S.cycles.device = 'GPU'
except Exception as e: print('cpu', e)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.45, .55, .7, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .35

def stuff(name, col, metal=.0, rough=.5, wear=0., glow=None, power=0., grain=.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if glow: b.inputs['Emission Color'].default_value = (*glow, 1); b.inputs['Emission Strength'].default_value = power
    if grain or wear:
        g = N.new('ShaderNodeNewGeometry'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .7; L.new(g.outputs['Position'], n.inputs['Vector'])
        r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = max(.05, rough - .13); r.inputs[4].default_value = min(1, rough + .16); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Roughness'])
        d = N.new('ShaderNodeTexNoise'); d.inputs['Scale'].default_value = 2.1; d.inputs['Detail'].default_value = 6; L.new(g.outputs['Position'], d.inputs['Vector']); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*[c * (1 - grain) for c in col], 1); x.inputs[7].default_value = (*[min(1, c * (1 + grain)) for c in col], 1); L.new(d.outputs[0], x.inputs[0]); top = x.outputs[2]
        if wear:          # paint gone where the edge is sharp: the smoothed normal leaves the true one
            bv = N.new('ShaderNodeBevel'); bv.samples = 8; bv.inputs[0].default_value = .035; dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L.new(bv.outputs[0], dt.inputs[0]); L.new(g.outputs['Normal'], dt.inputs[1]); e = N.new('ShaderNodeMapRange'); e.inputs[1].default_value = .995; e.inputs[2].default_value = .9; L.new(dt.outputs['Value'], e.inputs[0])
            w = N.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 14; w.inputs['Detail'].default_value = 10; w.inputs['Roughness'].default_value = .8; L.new(g.outputs['Position'], w.inputs['Vector']); q = N.new('ShaderNodeMapRange'); q.inputs[1].default_value = .62 - .2 * wear; q.inputs[2].default_value = .72 - .2 * wear; L.new(w.outputs[0], q.inputs[0])
            k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; L.new(e.outputs[0], k.inputs[0]); L.new(q.outputs[0], k.inputs[1]); y = N.new('ShaderNodeMix'); y.data_type = 'RGBA'; y.inputs[7].default_value = (.55, .56, .57, 1); L.new(k.outputs[0], y.inputs[0]); L.new(top, y.inputs[6]); top = y.outputs[2]; L.new(k.outputs[0], b.inputs['Metallic'])
        L.new(top, b.inputs['Base Color'])
    return m
CY, OR, GR = (.16, .62, .85), (1., .30, .05), (.18, .8, .3)
M = dict(paint=stuff('paint', (.050, .058, .066), 0, .46, .8, grain=.22), light=stuff('light', (.090, .102, .114), 0, .42, .7, grain=.18), pale=stuff('pale', (.42, .43, .42), 0, .5, .5, grain=.12), steel=stuff('steel', (.33, .34, .36), 1, .34, grain=.2), wall=stuff('wall', (.020, .024, .029), 0, .5, .55, grain=.25), lit=stuff('lit', (.008, .03, .042), 0, .4, glow=CY, power=.025), dark=stuff('dark', (.012, .014, .017), 0, .6, grain=.2),
    glass=stuff('glass', (.0045, .0085, .0125), 0, .22), rubber=stuff('rubber', (.018, .02, .023), 0, .75, grain=.15), orange=stuff('orange', (.42, .085, .012), 0, .45, 1., grain=.2), key=stuff('key', (.036, .042, .049), 0, .46, .75, grain=.2), keyon=stuff('keyon', (.012, .05, .068), 0, .42, .5, CY, .045, .15), keyhot=stuff('keyhot', (.06, .072, .084), 0, .45, .75, grain=.2),
    cy=stuff('cy', (0, 0, 0), glow=CY, power=2.2), or_=stuff('or_', (0, 0, 0), glow=OR, power=2.2), gr=stuff('gr', (0, 0, 0), glow=GR, power=1.5), off=stuff('off', (.012, .02, .024), 0, .3), dim=stuff('dim', (.02, .05, .06), glow=CY, power=.12), node=stuff('node', (.46, .10, .015), 0, .4, .8, OR, .10, .15), green=stuff('green', (.012, .06, .03), 0, .4, .6, GR, .03, .15))

def ring(w, h, c, d, n=0):          # the outline d inside a box w x h with corners cut by c; n: a circle instead
    if n: r = w / 2 - d; return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    x, y = w / 2 - d, h / 2 - d; c = [max(.02, q - d * R2) for q in (c if isinstance(c, (list, tuple)) else [c] * 4)]          # cuts: top left, top right, bottom right, bottom left
    return [(-x, y - c[0]), (-x + c[0], y), (x - c[1], y), (x, y - c[1]), (x, -y + c[2]), (x - c[2], -y), (-x + c[3], -y), (-x, -y + c[3])]
def stack(w, h, c, prof, n=0, at=(0, 0), close=True):          # prof: (inset, height, stuff of the face up to here)
    v, f, mi, ms = [], [], [], []; k = n or 8
    for i, (d, z, m) in enumerate(prof):
        v += [((x + at[0]) * U, (y + at[1]) * U, z * U) for x, y in ring(w, h, c, d, n)]
        if i:
            if m not in ms: ms.append(m)
            for j in range(k): a, b = (i - 1) * k + j, (i - 1) * k + (j + 1) % k; f.append((a, b, b + k, a + k) if n else (b, a, a + k, b + k)); mi.append(ms.index(m))
    if close: f.append(tuple(range((len(prof) - 1) * k, len(prof) * k)) if n else tuple(reversed(range((len(prof) - 1) * k, len(prof) * k)))); mi.append(ms.index(prof[-1][2]))
    me = bpy.data.meshes.new('p'); me.from_pydata(v, [], f); [me.materials.append(M[m]) for m in ms]
    for p, m in zip(me.polygons, mi): p.material_index = m
    o = bpy.data.objects.new('p', me); S.collection.objects.link(o); return o
def screw(x, y, r=7, z=0): stack(r * 2, 0, 0, [(0, z - 1, 'steel'), (0, z + 1.5, 'steel'), (1.4, z + 3, 'steel'), (r * .52, z + 3, 'steel'), (r * .56, z + .6, 'dark')], 24 if r > 5 else 16, (x, y)); 
def bar(x, y, w, h, z, m, c=1): return stack(w, h, c, [(0, z - 2, m), (0, z, m), (1, z + 1, m)], 0, (x, y))
def slot(x, y, w, h, z): stack(w, h, h / 3, [(0, z + .2, 'steel'), (1.5, z + .8, 'steel'), (3, z - 3, 'dark')], 0, (x, y))

def lights(big):
    def area(x, y, z, sz, e, col):
        l = bpy.data.lights.new('l', 'AREA'); l.size = sz * U; l.energy = e; l.color = col; o = bpy.data.objects.new('l', l); S.collection.objects.link(o); o.location = (x * U, y * U, z * U); o.rotation_euler = (__import__('mathutils').Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 2.6; s.angle = .12; s.color = (1, .96, .9); o = bpy.data.objects.new('s', s); S.collection.objects.link(o); o.rotation_euler = (math.radians(-42), math.radians(-30), 0)
    s = bpy.data.lights.new('s2', 'SUN'); s.energy = .5; s.angle = .4; s.color = (.5, .7, 1); o = bpy.data.objects.new('s2', s); S.collection.objects.link(o); o.rotation_euler = (math.radians(50), math.radians(35), 0)
def even(a, m, axis):          # between the corners: the middle, fading over into itself, so that it can be laid again and again
    a = np.moveaxis(a, axis, 0); n = a.shape[0]; lo, hi = m, n - m; k = min(24, (hi - lo) // 4); mid = a[lo:hi].copy(); w = np.linspace(0, 1, k).reshape(-1, *[1] * (a.ndim - 1)); mid[-k:] = mid[-k:] * (1 - w) + a[lo - k:lo] * w if lo >= k else mid[-k:]
    a[lo:hi] = mid; return np.moveaxis(a, 0, axis)
def flat(a, m, axis):          # small parts are pulled, not laid: the same all along
    a = np.moveaxis(a, axis, 0); n = a.shape[0]; mid = a[m:n - m].mean(0, keepdims=True); w = np.minimum(1, np.minimum(np.arange(n) - m + 10, n - m - 1 - np.arange(n) + 10) / 10.).clip(0, 1).reshape(-1, *[1] * (a.ndim - 1)); a[:] = a * (1 - w) + mid * w; return np.moveaxis(a, 0, axis)
def shoot(name, w, h, pad, mode=None, m=0, mv=None, clear=None, wrap=False):          # clear: (how far in, how much of the glass stays)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(w + pad * 2, h + pad * 2) * U; o = bpy.data.objects.new('c', c); S.collection.objects.link(o); o.location = (0, 0, 20); S.camera = o; lights(max(w, h))
    X, Y = (w + pad * 2) * 2, (h + pad * 2) * 2; S.render.resolution_x, S.render.resolution_y = X, Y; S.render.resolution_percentage = 100; p = os.path.join(OUT, '_' + name + '.png'); S.render.filepath = p; bpy.ops.render.render(write_still=True)          # two dots to a unit: sharp on large screens too
    im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; a = np.array(im.pixels[:], np.float32).reshape(Y, X, 4)[::-1].copy(); os.remove(p)
    if mode: f = even if mode == 'tile' else flat; a = f(a, m * 2, 1); a = f(a, (mv or m) * 2, 0)
    if clear: q = int(clear[0] * 2); a[q:-q, q:-q, 3] *= clear[1]
    q = bpy.data.images.new('q', X, Y, alpha=True); q.colorspace_settings.name = 'Non-Color'; q.alpha_mode = 'STRAIGHT'; q.pixels = a[::-1].ravel().tolist(); q.filepath_raw = os.path.join(OUT, name + '.png'); q.file_format = 'PNG'; q.save()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    print('made', name, X, Y)
want = lambda n: not ONLY or any(n.startswith(x) for x in ONLY)

if want('panel'):          # a window: painted frame, bolted at the corners, dark glass let into it
    w, h = 496, 496; stack(w, h, [34, 34, 34, 34], [(0, 0, 'paint'), (0, 12, 'paint'), (3, 15, 'paint'), (17, 15, 'paint'), (19, 13, 'dark'), (20, 5, 'rubber'), (23, 5, 'rubber'), (24, 2, 'glass'), (40, 2, 'glass')])
    for sx in (-1, 1):
        for sy in (-1, 1):
            screw(sx * (w / 2 - 25), sy * (h / 2 - 25), 6, 15) if 0 else None
            stack(52, 9, 2, [(0, 13, 'light'), (0, 18, 'light'), (1.5, 19.5, 'light')], 0, (sx * (w / 2 - 66), sy * (h / 2 - 9.5))); screw(sx * (w / 2 - 82), sy * (h / 2 - 9.5), 3.4, 19.5); screw(sx * (w / 2 - 50), sy * (h / 2 - 9.5), 3.4, 19.5)
            stack(9, 52, 2, [(0, 13, 'light'), (0, 18, 'light'), (1.5, 19.5, 'light')], 0, (sx * (w / 2 - 9.5), sy * (h / 2 - 66))); screw(sx * (w / 2 - 9.5), sy * (h / 2 - 82), 3.4, 19.5); screw(sx * (w / 2 - 9.5), sy * (h / 2 - 50), 3.4, 19.5)
    shoot('panel', w, h, 8, 'tile', 112, None, (40, .95))
for n, top, lamp, z, rim in (('key', 'key', 'off', 9, 'dark'), ('key_hot', 'keyhot', 'dim', 9, 'dark'), ('key_on', 'keyon', 'cy', 5, 'dark'), ('key_dead', 'rubber', 'dark', 3, 'dark'), ('key_go', 'orange', 'or_', 9, 'dark')):          # a key in its well, with a lamp under its lower edge
    if want('key') and (not ONLY or n in ONLY or 'key' in ONLY):
        w, h = 128, 52; stack(w, h, 7, [(0, 0, 'steel'), (1.2, 1.2, 'steel'), (2.2, 1, 'dark'), (3.2, -5, 'dark'), (10, -5, 'dark')]); stack(w - 7, h - 7, 5.5, [(0, -4, top), (0, z - 2, top), (2, z, top), (5, z - .5, top)]); bar(0, -h / 2 + 6.6, w - 26, 2.2, z - .3, lamp, .5); shoot(n, w, h, 4, 'pull', 20, 16)
for n, fr, face, lamp in (('row', 'paint', 'dark', None), ('row_hot', 'light', 'dark', None), ('row_on', 'light', 'lit', 'cy'), ('row_mine', 'light', 'dark', 'or_')):          # a line of a list: a shallow tray with a lamp at its head
    if want('row'):
        w, h = 240, 88; stack(w, h, [10, 10, 10, 10], [(0, 0, fr), (0, 5, fr), (1.6, 6.6, fr), (4, 6.6, fr), (5.2, 1.5, 'dark'), (9, 1.5, face)]); bar(-w / 2 + 9.5, 0, 3.6, h - 26, 3, lamp) if lamp else None; shoot(n, w, h, 4, 'pull', 26, 26)
for n, top, lamp, z in (('disc', 'key', None, 9), ('disc_hot', 'keyhot', 'dim', 9), ('disc_on', 'keyon', 'cy', 5), ('disc_dead', 'rubber', None, 3), ('disc_go', 'orange', 'or_', 9)):          # a round key
    if want('disc'):
        stack(180, 0, 0, [(0, 0, 'steel'), (2, 3, 'steel'), (6, 3, 'steel'), (8, 0, 'dark')] + ([(9, -1, lamp), (13, -1, lamp)] if lamp else [(9, -4, 'dark'), (13, -4, 'dark')]) + [(14, -5, 'dark'), (20, -5, 'dark')], 96, close=False); stack(150, 0, 0, [(0, -4, top), (0, z - 3, top), (4, z, top), (14, z - 1, top), (30, z - 2.4, top), (60, z - 3, top)], 96); shoot(n, 184, 184, 4)
for n, fr, face, lamp in (('node', 'steel', 'dark', 'dim'), ('node_can', 'steel', 'green', 'gr'), ('node_on', 'orange', 'node', 'or_'), ('node_off', 'paint', 'rubber', 'dark'), ('node_relic', 'pale', 'dark', 'or_')):          # a socket on the drawing of a ship
    if want('node'):
        w = 112; stack(w, w, 15, [(0, 0, fr), (0, 7, fr), (2.5, 9.5, fr), (9, 9.5, fr), (11, 7, 'dark'), (12, 3, lamp), (15, 3, lamp), (16, 4, 'rubber'), (18, 4, face), (18, 9, face), (20, 11, face), (26, 10.5, face)]); [screw(sx * 47, sy * 0, 3, 9.5) for sx in (-1, 1) for sy in (0,)]; shoot(n, w, w, 4)
if want('bezel'):          # the ring around the radar
    stack(500, 0, 0, [(0, 0, 'paint'), (0, 12, 'paint'), (3, 15, 'paint'), (17, 15, 'paint'), (19, 12, 'dark'), (22, 6, 'rubber'), (25, 6, 'steel'), (27, 2, 'steel')], 160, close=False)
    for i in range(72): a = i * math.pi / 36; o = bar(0, 0, 1.4 if i % 6 else 2.6, 5 if i % 6 else 9, 15.2, 'pale', .2); o.rotation_euler.z = -a; o.location = (math.sin(a) * (240 if i % 6 else 240) * U, math.cos(a) * 240 * U, 0)
    for i in range(4): a = math.pi / 4 + i * math.pi / 2; screw(math.sin(a) * 240 - 0, math.cos(a) * 240, 4.4, 15)
    shoot('bezel', 500, 500, 6)
if want('trough'): w, h = 160, 28; stack(w, h, 6, [(0, 0, 'steel'), (1.4, 2, 'steel'), (4, 2, 'steel'), (5.5, -3, 'dark'), (9, -3, 'glass')]); shoot('trough', w, h, 2, 'pull', 14, 12)
for n, top, lamp, z in (('chip', 'key', 'off', 6), ('chip_hot', 'keyhot', 'dim', 6), ('chip_on', 'keyon', 'cy', 4), ('chip_dead', 'rubber', 'dark', 2)):          # a small key, for the many
    if want('chip'): w, h = 80, 40; stack(w, h, 6, [(0, 0, 'steel'), (1, 1, 'steel'), (1.8, 1, 'dark'), (2.6, -4, 'dark'), (8, -4, 'dark')]); stack(w - 5, h - 5, 5, [(0, -3, top), (0, z - 1.5, top), (1.6, z, top), (4, z - .4, top)]); bar(0, -h / 2 + 5.4, w - 22, 1.8, z - .2, lamp, .4); shoot(n, w, h, 3, 'pull', 14, 13)
if want('pane'):          # a thin frame with see-through glass, for what lies over the view
    w, h = 200, 200; stack(w, h, [14, 14, 14, 14], [(0, 0, 'paint'), (0, 6, 'paint'), (1.6, 7.6, 'paint'), (6, 7.6, 'paint'), (7.4, 5, 'dark'), (8, 1, 'rubber'), (9.4, 1, 'glass'), (20, 1, 'glass')]); [screw(sx * (w / 2 - 22), sy * (h / 2 - 3.8), 2, 7.6) for sx in (-1, 1) for sy in (-1, 1)]; shoot('pane', w, h, 4, 'tile', 34, None, (14, .8))
if want('box'):          # a small window
    w, h = 240, 240; stack(w, h, [18, 18, 18, 18], [(0, 0, 'paint'), (0, 9, 'paint'), (2, 11, 'paint'), (11, 11, 'paint'), (12.5, 9, 'dark'), (13.4, 3, 'rubber'), (15, 3, 'rubber'), (16, 1, 'glass'), (26, 1, 'glass')]); [screw(sx * (w / 2 - 30), sy * (h / 2 - 6.5), 2.8, 11) for sx in (-1, 1) for sy in (-1, 1)]; shoot('box', w, h, 6, 'tile', 46, None, (24, .96))
if want('wall'):          # plating, laid side by side and over one another
    for x in range(-1, 3):
        for y in range(-1, 3):
            X, Y = (x - .5) * 256, (y - .5) * 128 * 2; big = (x + y) % 2 == 0
            for a, b, c, d in ([(0, 0, 252, 252)] if big else [(0, 64, 252, 124), (0, -64, 252, 124)]):
                stack(c, d, 7, [(0, -6, 'dark'), (0, 0, 'wall'), (1.6, 1.6, 'wall'), (8, 1.6, 'wall')], 0, (X + a, Y + b)); [screw(X + a + sx * (c / 2 - 11), Y + b + sy * (d / 2 - 11), 2.6, 1.6) for sx in (-1, 1) for sy in (-1, 1)]
            if big: stack(120, 70, 8, [(0, 1.4, 'wall'), (1.6, 3, 'wall'), (6, 3, 'wall'), (8, .4, 'dark'), (10, .4, 'rubber')], 0, (X, Y)); [bar(X, Y + q * 9, 92, 4, 1.6, 'wall', 1) for q in range(-2, 3)]
    stack(2000, 2000, 1, [(0, -9, 'dark'), (1, -8, 'dark')]); shoot('wall', 512, 512, 0)
if want('knob'): stack(44, 0, 0, [(0, 0, 'dark'), (0, 9, 'steel'), (3, 12, 'steel'), (8, 11, 'key'), (14, 9, 'key')], 48); shoot('knob', 44, 44, 4)
if want('sw'):
    for n, x, m in (('sw_off', -15, 'off'), ('sw_on', 15, 'cy')): stack(76, 40, 12, [(0, 0, 'steel'), (1.6, 2.4, 'steel'), (4, 2.4, 'steel'), (6, -5, 'dark'), (9, -5, m), (13, -5, m)]); stack(34, 34, 9, [(0, -4, 'light'), (0, 8, 'light'), (3, 11, 'light'), (9, 9, 'light')], 0, (x, 0)); [bar(x + d, 0, 1.6, 16, 9.5, 'dark', .2) for d in (-4, 0, 4)]; shoot(n, 76, 40, 4)
if want('head'):          # the strip along the top of a page
    w, h = 480, 96; stack(w, h + 20, 2, [(0, 0, 'paint'), (0, 12, 'paint'), (2, 14, 'paint'), (6, 14, 'paint')], 0, (0, 10)); bar(0, -h / 2 + 12, w + 20, 2.4, 14, 'dark'); bar(0, -h / 2 + 7, w + 20, 1.6, 14, 'orange')
    shoot('head', w, h, 0, 'tile', 60, 40)

if want('cargo'):          # what the market sells, seen from the front and above
    import mathutils
    def cube(x, y, z, a, b, c, m, bev=.02):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (a, b, c); bpy.ops.object.transform_apply(location=False, scale=True); q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 2; o.data.materials.append(M[m]); return o
    def tube(x, y, z, r, l, m, ax='Z', bev=.02, n=48):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=l, location=(x, y, z), vertices=n, rotation={'Z': (0, 0, 0), 'X': (0, math.pi / 2, 0), 'Y': (math.pi / 2, 0, 0)}[ax]); o = bpy.context.object; q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 2; o.data.materials.append(M[m]); return o
    M |= dict(sage=stuff('sage', (.16, .22, .13), 0, .5, .9, grain=.15), white=stuff('white', (.55, .56, .55), 0, .45, .7, grain=.08), red=stuff('red', (.45, .02, .015), 0, .4, .3), brass=stuff('brass', (.62, .42, .16), 1, .3, grain=.15), ingot=stuff('ingot', (.52, .55, .60), 1, .24, grain=.2), board=stuff('board', (.01, .11, .05), 0, .35), ice=stuff('ice', (.25, .55, .75), 0, .15, glow=CY, power=.35))
    def crate(x, y, z, a, b, c, m, band='dark'):
        cube(x, y, z, a, b, c, m, .03); [cube(x + sx * a * .36, y, z, a * .07, b * 1.03, c * 1.03, band, .01) for sx in (-1, 1)]; [cube(x + sx * a * .47, y + sy * b * .47, z + sz * c * .47, a * .13, b * .13, c * .13, 'steel', .015) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    def food(): crate(-.35, .1, .4, 1.1, .8, .8, 'sage'); crate(.62, .15, .3, .7, .7, .6, 'sage'); crate(-.2, .1, 1.05, .8, .6, .45, 'sage'); [cube(-.35 + d, -.31, .42, .22, .02, .3, 'pale', .004) for d in (0,)]
    def meds(): cube(0, 0, .45, 1.6, .8, .9, 'white', .06); cube(0, 0, .62, 1.62, .82, .03, 'dark', .004); cube(0, -.41, .36, .34, .03, .11, 'red', .004); cube(0, -.41, .36, .11, .03, .34, 'red', .004); [cube(d, -.42, .62, .16, .05, .16, 'steel', .01) for d in (-.5, .5)]; cube(0, 0, .97, .7, .1, .07, 'dark', .02); [tube(.95 + i * .22, -.2, .16, .08, .32, 'ice') for i in range(2)]; [tube(.95 + i * .22, -.2, .35, .06, .07, 'white') for i in range(2)]
    def alloy():
        for r, n in enumerate((4, 3, 2)):
            for i in range(n): o = cube((i - (n - 1) / 2) * .46, 0, .16 + r * .29, .42, 1.3, .27, 'ingot' if (i + r) % 3 else 'brass', .05)
        cube(0, 0, -.0, 2.1, 1.4, .06, 'dark')
    def chips(): cube(0, .1, .25, 1.6, 1.0, .5, 'key', .04); cube(0, .1, .5, 1.45, .86, .05, 'rubber', .01); [cube((i % 4 - 1.5) * .35, .1 + (i // 4 - .5) * .4, .55, .3, .34, .05, 'board', .006) for i in range(8)]; [cube((i % 4 - 1.5) * .35, .1 + (i // 4 - .5) * .4, .6, .15, .15, .05, 'dark', .006) for i in range(8)]; [cube((i % 4 - 1.5) * .35 + d, .1 + (i // 4 - .5) * .4 - .14, .585, .012, .04, .02, 'brass', .002) for i in range(8) for d in np.linspace(-.12, .12, 7)]; o = cube(0, .75, .95, 1.6, .06, .9, 'key', .03); o.rotation_euler.x = -.25
    def helium(): [(tube(x, y, .75, .3, 1.2, 'white', bev=.12), tube(x, y, 1.42, .1, .16, 'steel'), tube(x, y, .95, .306, .1, 'ice', bev=.004), tube(x, y, .3, .306, .06, 'orange', bev=.004)) for x, y in ((-.68, 0), (0, .1), (.68, 0))]; [cube(0, y, z, 2.1, .06, .07, 'steel', .01) for y in (-.36,) for z in (.2, 1.15)]; [cube(x, -.36, .7, .07, .06, 1.3, 'steel', .01) for x in (-1.02, 1.02)]; cube(0, 0, .05, 2.1, .85, .1, 'dark')
    def parcel(): crate(0, 0, .5, 1.5, 1., 1., 'orange'); cube(.1, -.51, .55, .5, .03, .36, 'pale', .005); [cube(.1 + (i - 3) * .05, -.53, .52, .018 if i % 2 else .03, .01, .2, 'dark', .001) for i in range(7)]
    for n, f in (('food', food), ('meds', meds), ('alloy', alloy), ('chips', chips), ('helium', helium), ('parcel', parcel)):
        f(); c = bpy.data.cameras.new('c'); c.lens = 85; o = bpy.data.objects.new('c', c); S.collection.objects.link(o); o.location = (2.2, -6.6, 3.7); o.rotation_euler = (mathutils.Vector((.02, 0, .56)) - o.location).to_track_quat('-Z', 'Y').to_euler(); S.camera = o
        for loc, e, col, sz in (((-3, -3, 4.5), 330, (1, .95, .87), 1.6), ((4, -1, 2.5), 90, (.45, .7, 1), 2.), ((1, 4, 3), 260, (.6, .8, 1), 1.5)): l = bpy.data.lights.new('l', 'AREA'); l.size = sz; l.energy = e; l.color = col; q = bpy.data.objects.new('l', l); S.collection.objects.link(q); q.location = loc; q.rotation_euler = (mathutils.Vector((0, 0, .4)) - q.location).to_track_quat('-Z', 'Y').to_euler()
        S.render.resolution_x, S.render.resolution_y = 320, 224; S.render.filepath = os.path.join(OUT, 'cargo_' + n + '.png'); S.render.image_settings.color_depth = '8'; bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; print('made', n)

if want('logo') and os.environ.get('LOGO_FONT'):          # the name of the game in worn plate; LOGO_FONT: a heavy cut of the game's font (fontTools: wght 900)
    def word(z, off, ext, bev, m):
        c = bpy.data.curves.new('t', 'FONT'); c.body = '함선 전투'; c.font = bpy.data.fonts.load(os.environ['LOGO_FONT']); c.size = 1.; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = 1.04; c.offset = off; c.extrude = ext; c.bevel_depth = bev; c.bevel_resolution = 1; o = bpy.data.objects.new('t', c); S.collection.objects.link(o); o.location = (0, 0, z); o.data.materials.append(M[m]); return o
    word(.0, .018, .02, .006, 'dark'); word(.07, -.012, .05, .016, 'pale'); shoot('logo', 480, 120, 0)
