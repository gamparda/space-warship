"""dagger_cells.npz, longbow_cells.npz, quiver_cells.npz (from export_game.py, PART=escorts) -> destroyer.ship, sniper.ship, carrier.ship.   python make_escort_design.py DATADIR"""
import math, sys
from collections import deque
import numpy as np
D = sys.argv[1]; N6 = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
COND = {'conduit', 'reactor', 'capacitor', 'engine', 'sensor', 'core', 'turret', 'spinal', 'launcher', 'ring', 'coil', 'foundry', 'decoy', 'oracle', 'bay'}


class Grid:
    def __init__(s, f, cell):
        a = np.load(f'{D}/{f}_cells.npz')['area']; s.n = a.shape; s.C = cell; s.occ = a > .6 * cell * cell; out = np.zeros(s.n, bool); q = deque()
        for c in np.ndindex(s.n):                                                # what the skin encloses is ship
            if any(c[k] in (0, s.n[k] - 1) for k in range(3)) and not s.occ[c]: out[c] = True; q.append(c)
        while q:
            c = q.popleft()
            for d in N6:
                e = tuple(c[k] + d[k] for k in range(3))
                if s.inn(e) and not out[e] and not s.occ[e]: out[e] = True; q.append(e)
        s.occ |= ~out; s.typ = np.full(s.n, '', object); s.own = np.full(s.n, '-', object); s.arm = np.zeros(s.n); s.mounts = {}; s.order = []
        s.cells = [c for c in np.ndindex(s.n)]; s.P = {c: tuple((c[k] + .5 - s.n[k] / 2) * cell for k in range(3)) for c in s.cells}
        s.skin = np.zeros(s.n, bool)
        for c in s.cells: s.skin[c] = s.occ[c] and any(not s.inn(e) or not s.occ[e] for e in (tuple(c[k] + d[k] for k in range(3)) for d in N6))

    def inn(s, c): return all(0 <= c[k] < s.n[k] for k in range(3))

    def plate(s, f):
        """f(x, y, z) -> armour of the skin there, 0 for plain hull"""
        for c in s.cells:
            if s.occ[c]: a = f(*s.P[c]) if s.skin[c] else 0; s.typ[c] = 'armor' if a else 'hull'; s.arm[c] = a

    def put(s, name, t, f, a=0, new=False):
        """f: (x, y, z) -> bool, or a list of cells. new: also where the model left a gap"""
        L = f if isinstance(f, list) else [c for c in s.cells if (new or s.occ[c]) and f(*s.P[c])]; n = 0
        for c in L:
            if s.own[c] == '-': s.occ[c] = True; s.typ[c] = t; s.own[c] = name; s.arm[c] = a; n += 1
        assert n, name
        s.order.append(name); return n

    def near(s, p, k): return sorted((c for c in s.cells if s.occ[c] and s.own[c] == '-'), key=lambda c: sum((s.P[c][i] - p[i]) ** 2 for i in range(3)))[:k]

    def mount(s, name, t, p, n, k, a): s.put(name, t, s.near([p[i] - n[i] * s.C * .6 for i in range(3)], k), a); s.mounts[name] = (p, n)

    def bfs(s, src, goal, ok):
        prev = {c: None for c in src}; q = deque(src)
        while q:
            c = q.popleft()
            if goal(c): return c, prev
            for d in N6:
                e = tuple(c[k] + d[k] for k in range(3))
                if s.inn(e) and e not in prev and ok(e): prev[e] = c; q.append(e)
        return None, prev

    def finish(s, path, head):
        struts = wires = 0; core = [c for c in s.cells if s.typ[c] == 'core']
        while True:
            _, seen = s.bfs(core, lambda c: False, lambda c: s.occ[c]); loose = {c for c in s.cells if s.occ[c] and c not in seen}
            if not loose: break
            c, prev = s.bfs(list(seen), lambda c: c in loose, lambda c: True)
            while c is not None:
                if not s.occ[c]: s.occ[c] = True; s.typ[c] = 'hull'; struts += 1
                c = prev[c]
        react = [c for c in s.cells if s.typ[c] == 'reactor']
        for name in s.order:
            L = [c for c in s.cells if s.own[c] == name]
            if s.typ[L[0]] not in COND: continue
            _, live = s.bfs(react, lambda c: False, lambda c: s.typ[c] in COND)
            if any(c in live for c in L): continue
            c, prev = s.bfs(list(live), lambda c: s.own[c] == name, lambda c: s.occ[c] and (s.own[c] in ('-', name) or s.typ[c] in COND)); assert c, name
            while c is not None:
                if s.own[c] == '-' and s.typ[c] != 'conduit': s.typ[c] = 'conduit'; s.arm[c] = 0; wires += 1
                c = prev[c]
        L = []; key = {n: i + 1 for i, n in enumerate(s.order)}
        for y in range(s.n[1]):
            for z in range(s.n[2]):
                x = 0
                while x < s.n[0]:
                    if not s.occ[x, y, z]: x += 1; continue
                    k = (s.typ[x, y, z], s.own[x, y, z], s.arm[x, y, z]); e = x
                    while e + 1 < s.n[0] and s.occ[e + 1, y, z] and (s.typ[e + 1, y, z], s.own[e + 1, y, z], s.arm[e + 1, y, z]) == k: e += 1
                    L.append((key.get(k[1], 0), f'box {k[0]} {k[1]} {x} {e} {y} {y} {z} {z} {k[2]:g}')); x = e + 1
        L.sort(key=lambda t: t[0]); g = lambda v: '%.4g' % v
        open(f'{D}/{path}', 'w', newline='\n').write(head % s.n + '\n'.join(t[1] for t in L) + '\n' + '\n'.join('mount %s %s' % (n, ' '.join(map(g, (*p, *q)))) for n, (p, q) in s.mounts.items()) + '\n')
        print(path, 'cells', int(s.occ.sum()), 'boxes', len(L), 'modules', len(s.order), 'struts', struts, 'wires', wires, {t: int((s.typ == t).sum()) for t in sorted(set(s.typ[s.occ]))})


r2 = lambda y, z, a, b: math.hypot(y - a, z - b)
face = lambda ang, d, x: (x, d * math.cos(math.radians(ang)), d * math.sin(math.radians(ang)))
unit = lambda ang: (0., round(math.cos(math.radians(ang)), 5), round(math.sin(math.radians(ang)), 5))

# ---------------------------------------------------------------- destroyer
G = Grid('dagger', 3.)
G.plate(lambda x, y, z: 45 if x > 58 else 22 if x > 0 else 14 if x > -66 else 8)
for n, a, b in (('A', 1, 1), ('B', -1, 1), ('C', 1, -1), ('D', -1, -1)): G.put('TORP_' + n, 'magazine', lambda x, y, z: -23 < x < 27 and r2(y, z, 22.6 * a, 4.1 * b) < 4.0, 2)
for n, a, b, r in (('L', 11.6, 0, 11.5), ('R', -11.6, 0, 11.5), ('U', 0, 9, 5.), ('D', 0, -9, 5.)): G.put('ENG_' + n, 'engine', lambda x, y, z: x < -66 and r2(y, z, a, b) < r, 5)
for n, f in (('L', lambda x, y, z: y > 27 and x < -27), ('R', lambda x, y, z: y < -27 and x < -27), ('U', lambda x, y, z: z > 12 and x < -45), ('D', lambda x, y, z: z < -12 and x < -45)): G.put('RAD_' + n, 'radiator', f)
G.put('CORE', 'core', lambda x, y, z: -34 < x < -24 and abs(y) < 5 and abs(z) < 4, 12, True)
G.put('REACTOR', 'reactor', lambda x, y, z: -58 < x < -42 and abs(y) < 8 and abs(z) < 5, 10, True)
for s, n in ((1, 'L'), (-1, 'R')):
    G.put('CAP_' + n, 'capacitor', lambda x, y, z: -20 < x < -6 and 5 < y * s < 11 and abs(z) < 4)
    G.put('TANK_' + n, 'tank', lambda x, y, z: 6 < x < 36 and 3 < y * s < 11 and abs(z) < 4.6, 2)
    G.put('RCS_F' + n, 'rcs', G.near((58, 10 * s, 0), 2)); G.put('RCS_A' + n, 'rcs', G.near((-67, 23 * s, 0), 2)); u = 'U' if s > 0 else 'D'
    G.put('RCS_F' + u, 'rcs', G.near((58, 0, 4 * s), 2)); G.put('RCS_A' + u, 'rcs', G.near((-66, 0, 11 * s), 2))
    G.put('SENS_' + u, 'sensor', G.near((-38, 0, 13 * s), 4)); G.mount('TUR_' + u, 'turret', (2, 0, 9.3 * s), (0, 0, s), 9, 14)
for i, (x, y, z) in enumerate(((28, 7.4, 6.6), (28, -7.4, 6.6), (28, 7.4, -6.6), (28, -7.4, -6.6), (-44, 15.5, 10.4), (-44, -15.5, 10.4), (-44, 15.5, -10.4), (-44, -15.5, -10.4))): G.mount(f'PD_{i + 1}', 'pd', (x, y, z), (0, 0, 1 if z > 0 else -1), 1, 8)
G.put('MAG', 'magazine', G.near((-4, 0, 0), 4), 5)
G.finish('destroyer.ship', '''# DAGGER, 180 m torpedo destroyer. Generated by ship/make_escort_design.py from the Blender model. 3 m cells.
# Runs in, throws four heavy torpedoes, runs out. Hit a torpedo and it goes up. dash: the drives at several times their thrust for a few seconds.
name DAGGER
cell 3
size %d %d %d
param role 1
param mass_k .22
param hp_k .6
param sig .6
param radius 100
param tip 90
param bow 92
param reactor_w 3.5e9
param cap_j 3e10
param engine_n 2.3e9
param rcs_n 3e7
param heat_j 1.1e11
param rad_w 5e9
param eng_heat 1.8e9
param dash 2.5
param dash_t 6
param dash_cd 40
param tur_j 5e9
param muzzle 14
param pivot 3.4
param slew 16
param pd_dps 55
param m_ammo 0
param m_salvo 0
param torp_dmg 40000
param torp_hp 4500
param torp_reload 45
param over .012
param best_lo 6000
param best_hi 22000
''')

# ---------------------------------------------------------------- sniper
G = Grid('longbow', 10.)
G.plate(lambda x, y, z: 45 if x > -20 and math.hypot(y, z) < 40 else 30 if -150 < x and math.hypot(y, z) > 48 else 25)
G.put('SPINAL', 'spinal', lambda x, y, z: x > -150 and abs(y) < 5 and abs(z) < 5, 30, True)
for i in range(6): _, a, b = face(30 + 60 * i, 41, 0); G.put(f'CAP_{i + 1}', 'capacitor', lambda x, y, z: -146 < x < -30 and r2(y, z, a, b) < 13.6, 6)
G.put('SCOPE', 'sensor', lambda x, y, z: -42 < x < 98 and r2(y, z, 0, 58) < 12, 4)
G.put('ENG_M', 'engine', lambda x, y, z: x < -290 and math.hypot(y, z) < 29, 10)
for i in range(4):
    _, a, b = face(45 + 90 * i, 37, 0); G.put('ENG_' + 'ABCD'[i], 'engine', lambda x, y, z: x < -290 and r2(y, z, a, b) < 12, 10)
    q = lambda y, z: int((math.degrees(math.atan2(z, y)) % 360) // 90) == i
    G.put('RAD_' + 'ABCD'[i], 'radiator', lambda x, y, z: x < -170 and math.hypot(y, z) > 58 and q(y, z))
G.put('REACTOR_A', 'reactor', lambda x, y, z: -230 < x < -195 and abs(y) < 16 and abs(z) < 16, 20, True); G.put('REACTOR_B', 'reactor', lambda x, y, z: -194 < x < -160 and abs(y) < 16 and abs(z) < 16, 20, True)
for s, n in ((1, 'L'), (-1, 'R')): G.put('TANK_' + n, 'tank', lambda x, y, z: -230 < x < -170 and 18 < y * s < 36 and abs(z) < 26, 4)
G.put('CORE', 'core', lambda x, y, z: -62 < x < -38 and abs(y) < 6 and -88 < z < -68, 30, True); G.put('SENS_D', 'sensor', G.near((-56, 0, -108), 3))
for s, n in ((1, 'U'), (-1, 'D')): G.mount('TUR_' + n, 'turret', (-192, 0, 45.6 * s), (0, 0, s), 9, 30); G.put('MAG_' + n, 'magazine', G.near((-205, 0, 26 * s), 3), 10)
for n, p in (('FL', (236, 62, 0)), ('FR', (236, -62, 0)), ('FU', (236, 0, 30)), ('FD', (236, 0, -30)), ('AL', (-272, 48, 0)), ('AR', (-272, -48, 0)), ('AU', (-272, 0, 48)), ('AD', (-272, 0, -48))): G.put('RCS_' + n, 'rcs', G.near(p, 2))
for i, (a, d, x) in enumerate(((60, 59, -31), (120, 59, -31), (0, 59, -31), (180, 59, -31), (45, 49.6, -262), (135, 49.6, -262), (225, 49.6, -262), (315, 49.6, -262))): G.mount(f'PD_{i + 1}', 'pd', face(a, d, x), unit(a), 1, 15)
G.finish('sniper.ship', '''# LONGBOW, 700 m sniper. Generated by ship/make_escort_design.py from the Blender model. 10 m cells.
# The ship is one gun: a single very heavy, very fast shot from far away, then a long time in the dark. scope: how far off it can pick out single parts.
name LONGBOW
cell 10
size %d %d %d
param role 2
param mass_k 6
param hp_k 1.8
param sig 1.6
param radius 370
param tip 340
param bow 352
param reactor_w 1.4e10
param cap_j 2e11
param engine_n 6.5e9
param rcs_n 2.6e8
param heat_j 5e11
param rad_w 1.2e10
param eng_heat 5e9
param spin_v 60000
param spin_dmg 45000
param over .09
param spin_kg 300
param spin_spool 10
param spin_dark 28
param steer 2.5
param scope 300000
param lock_k 1.6
param locks 1
param tur_j 8e9
param tur_w 1.6e9
param slug_dmg 200
param muzzle 36
param pivot 8.7
param slew 8
param pd_dps 70
param m_ammo 0
param m_salvo 0
param best_lo 80000
param best_hi 250000
''')

# ---------------------------------------------------------------- carrier
G = Grid('quiver', 20.)
G.plate(lambda x, y, z: 40 if x > 600 else 26 if abs(y) < 36 else 18 if x > -440 else 24)
for s, n in ((1, 'L'), (-1, 'R')):
    for k, z in (('U', 92), ('M', 0), ('D', -92)): G.put('ENG_' + n + k, 'engine', lambda x, y, zz: x < -650 and 0 < y * s < 84 and abs(zz - z) < 44, 10)
    for k, z, x0, x1 in (('U', 94, 430, -350), ('M', 0, 545, -430), ('D', -94, 430, -350)):                      # the lifts and ready racks of a tunnel: without them it launches nothing
        G.put('BAY_' + n + k, 'bay', lambda x, y, zz: -150 < x < 230 and 34 < y * s < 140 and abs(zz - z) < 46 and (y * s < 60 or abs(zz - z) > 30), 8)
    G.put('RAD_' + n, 'radiator', lambda x, y, z: x < -470 and y * s > 90 and abs(z) < 30)
    G.put('TANK_' + n, 'tank', lambda x, y, z: -620 < x < -480 and 40 < y * s < 82 and 50 < abs(z) < 130, 4)
for k, u in (('U', 1), ('D', -1)):
    G.put('RAD_' + k, 'radiator', lambda x, y, z: x < -480 and z * u > 150 and abs(y) > 50)
    G.put('CAP_' + k, 'capacitor', lambda x, y, z: -420 < x < -330 and abs(y) < 22 and 30 < z * u < 120, 6)
G.put('REACTOR_A', 'reactor', lambda x, y, z: -620 < x < -560 and abs(y) < 40 and abs(z) < 42, 20, True); G.put('REACTOR_B', 'reactor', lambda x, y, z: -540 < x < -480 and abs(y) < 40 and abs(z) < 42, 20, True)
G.put('CORE', 'core', lambda x, y, z: -160 < x < -80 and abs(y) < 20 and 110 < z < 170, 30, True)
G.put('SENS_U', 'sensor', lambda x, y, z: -160 < x < -90 and abs(y) < 22 and z > 218, 4); G.put('SENS_B', 'sensor', lambda x, y, z: x > 700, 20)
G.put('JAM', 'jammer', G.near((-120, 0, -180), 6), 6); G.put('DECOY', 'decoy', G.near((300, 0, 120), 8), 6)
for n, p, u in (('FU', (250, 0, 174), 1), ('AU', (-300, 0, 181), 1), ('FD', (250, 0, -158), -1), ('AD', (-300, 0, -172), -1)): G.mount('TUR_' + n, 'turret', p, (0, 0, u), 6, 24)
for k, u in (('U', 1), ('D', -1)): G.put('MAG_' + k, 'magazine', G.near((0, 0, 100 * u), 8), 12)
for n, p in (('FL', (640, 20, 0)), ('FR', (640, -20, 0)), ('FU', (560, 0, 122)), ('FD', (560, 0, -104)), ('AL', (-560, 84, 0)), ('AR', (-560, -84, 0)), ('AU', (-560, 0, 150)), ('AD', (-560, 0, -150))): G.put('RCS_' + n, 'rcs', G.near(p, 2))
i = 0
for s in (1, -1):
    for z, y in ((94, 137), (0, 137), (-94, 137)):
        for x in (300, -40, -280): i += 1; G.mount(f'PD_{i}', 'pd', (x, y * s, z), (0, s, 0), 1, 12)
for u, z in ((1, 150), (-1, -132)): i += 1; G.mount(f'PD_{i}', 'pd', (470, 0, z), (0, 0, u), 1, 12)
G.finish('carrier.ship', '''# QUIVER, 1500 m carrier. Generated by ship/make_escort_design.py from the Blender model. 20 m cells.
# Almost no guns of its own: 24 craft in six tunnels. They hunt what is designated, or shoot down what flies at the ship. Hit the bays and they stay at home.
name QUIVER
cell 20
size %d %d %d
param role 3
param mass_k 9
param hp_k 3
param hold 60
param sig 2.4
param radius 780
param tip 260
param bow 742
param reactor_w 3e10
param cap_j 3e11
param engine_n 2.2e10
param rcs_n 2.2e9
param heat_j 1.2e12
param rad_w 3e10
param eng_heat 1.2e10
param craft 24
param craft_t 30
param bay_y 86
param bay_z 94
param locks 6
param scope 150000
param tur_j 8e9
param tur_w 1.6e9
param slug_dmg 160
param muzzle 30
param pivot 7
param slew 9
param ammo 500
param pd_range 14000
param pd_dps 90
param m_ammo 0
param m_salvo 0
param phantom_n 2
param best_lo 60000
param best_hi 160000
''')
