"""titan_cells.npz + titan_mounts.json (from export_titan.py) -> titan.ship.   python make_titan_design.py DATADIR"""
import json, sys
from collections import deque
import numpy as np
D = sys.argv[1]; C = 80.; area = np.load(D + '/titan_cells.npz')['area']; NX, NY, NZ = area.shape; J = json.load(open(D + '/titan_mounts.json'))
occ = area > 400; N6 = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
pos = lambda c: tuple((c[k] + .5 - (NX, NY, NZ)[k] / 2) * C for k in range(3)); inn = lambda c: all(0 <= c[k] < (NX, NY, NZ)[k] for k in range(3))
for x in range(53, NX):                                          # armoured forebody is full of decks: fill what the skin encloses
    out = np.zeros((NY, NZ), bool); q = deque([(0, 0)]); out[0, 0] = True
    while q:
        y, z = q.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = y + a, z + b
            if 0 <= u < NY and 0 <= v < NZ and not out[u, v] and not occ[x, u, v]: out[u, v] = True; q.append((u, v))
    occ[x] |= ~out
typ = np.full((NX, NY, NZ), '', object); own = np.full((NX, NY, NZ), '-', object); arm = np.zeros((NX, NY, NZ))
skin = np.zeros_like(occ)
for c in np.argwhere(occ): skin[tuple(c)] = any(not inn(tuple(c + d)) or not occ[tuple(c + d)] for d in np.array(N6))
for c in map(tuple, np.argwhere(occ)):
    fore = c[0] >= 55; typ[c] = 'armor' if skin[c] and (fore or area[c] > 9000) else 'hull'; arm[c] = 140 if skin[c] and fore else 25 if typ[c] == 'armor' else 0
mounts = {}
def put(name, t, cells, a=0):
    n = 0
    for c in cells:
        c = tuple(int(k) for k in c)
        if inn(c) and own[c] == '-': occ[c] = True; typ[c] = t; own[c] = name; arm[c] = a; n += 1
    assert n, name
box = lambda x0, x1, y0, y1, z0, z1: [(x, y, z) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)]
def near(p, n, k, r=260):
    p = np.array(p) - np.array(n) * 45; L = [(np.linalg.norm(np.array(pos(c)) - p), c) for c in cand if own[c] == '-' and abs(pos(c)[0] - p[0]) < r]
    return [c for d, c in sorted(L)[:k] if d < r]
put('CORE', 'core', box(56, 58, 13, 15, 15, 16), 60)
put('SPINAL', 'spinal', box(60, 100, 14, 14, 14, 14), 40)
put('REACTOR_A', 'reactor', box(25, 30, 12, 16, 12, 16), 20); put('REACTOR_B', 'reactor', box(31, 36, 12, 16, 12, 16), 20)
put('CAP_A', 'capacitor', box(60, 65, 11, 12, 15, 16)); put('CAP_F', 'capacitor', box(60, 65, 16, 17, 12, 13))
put('FOUNDRY_L', 'foundry', box(66, 69, 10, 11, 13, 15)); put('FOUNDRY_R', 'foundry', box(66, 69, 17, 18, 13, 15))
put('MAG_U', 'magazine', box(74, 77, 13, 15, 16, 17), 40); put('MAG_D', 'magazine', box(70, 73, 13, 15, 11, 12), 40)
put('ORACLE', 'oracle', box(52, 54, 13, 15, 13, 15), 30)
allc = [tuple(c) for c in np.argwhere(occ)]; ang = lambda c: np.degrees(np.arctan2(pos(c)[2], pos(c)[1])) % 360; rad = lambda c: np.hypot(pos(c)[1], pos(c)[2])
for i in range(4): put('ENG_' + 'ABCD'[i], 'engine', [c for c in allc if c[0] <= 7 and int(ang(c) // 90) == i], 20)
for i in range(6): put(f'RING_{i + 1}', 'ring', [c for c in allc if abs(pos(c)[0] + 2060) < 125 and rad(c) > 880 and int(ang(c) // 60) == i], 30)
cage = {'COIL_1': (60, 640), 'RAD_1': (-190, 720), 'COIL_2': (-420, 690), 'RAD_2': (-900, 760), 'COIL_3': (-1330, 700), 'RAD_3': (-1700, 720), 'COIL_4': (-2330, 730), 'RAD_4': (-2620, 660), 'COIL_5': (-2900, 600)}
for n, (x, r) in cage.items():
    for h, f in (('U', lambda c: c[2] >= 14), ('D', lambda c: c[2] < 14)):
        put(n + h, 'coil' if n[0] == 'C' else 'radiator', [c for c in allc if abs(pos(c)[0] - x) < 85 and r - 190 < rad(c) < r + 110 and f(c)], 10)
cand = [c for c in allc if skin[c]]
top = lambda x, y, s: max((c for c in cand if c[0] == x and c[1] == y), key=lambda c: s * c[2])
def surf(name, t, x, y, s, k, a=30):
    c = top(x, y, s); p = pos(c); m = (p[0], p[1], p[2] + s * 40); put(name, t, near(m, (0, 0, s), k), a); return m
for n, x, y, s in (('SENS_U', 61, 14, 1), ('SENS_D', 59, 14, -1), ('SENS_F', 90, 14, 1), ('SENS_A', 88, 14, -1)): surf(n, 'sensor', x, y, s, 3)
for n, x, y, s in (('DECOY_U', 86, 12, 1), ('DECOY_D', 84, 16, -1)): surf(n, 'decoy', x, y, s, 3)
for i, (p, n) in enumerate((b[:3], b[3:]) for b in J['battery']): put(f'TUR_{i + 1}', 'turret', near(p, n, 4), 90); mounts[f'TUR_{i + 1}'] = (p, n)
for i, (x, y, s) in enumerate(((66, 12, 1), (66, 16, 1), (72, 12, 1), (72, 16, 1), (64, 12, -1), (64, 16, -1), (70, 12, -1), (70, 16, -1))):
    mounts[f'VLS_{i + 1}'] = (surf(f'VLS_{i + 1}', 'launcher', x, y, s, 3), (0, 0, s))
for i, (p, n) in enumerate((b[:3], b[3:]) for b in J['pd']): put(f'PD_{i + 1}', 'pd', near(p, n, 1), 30); mounts[f'PD_{i + 1}'] = (p, n)
for i, (x, y, z) in enumerate(((95, 11, 16), (95, 17, 16), (95, 11, 12), (95, 17, 12), (12, 5, 14), (12, 23, 14), (12, 14, 5), (12, 14, 23))):
    put(f'RCS_{i + 1}', 'rcs', sorted((c for c in allc if own[c] == '-'), key=lambda c: abs(c[0] - x) + abs(c[1] - y) + abs(c[2] - z))[:4], 20)
# four separate power trunks along the spine, tied together now and then
def wire(c):
    if own[c] == '-': occ[c] = True; typ[c] = 'conduit'; arm[c] = 0
for y, z in ((12, 12), (12, 16), (16, 12), (16, 16)):
    for x in range(37, 77): wire((x, y, z))
for x in (45, 55, 67):
    for k in range(12, 17):
        for c in ((x, k, 12), (x, k, 16), (x, 12, k), (x, 16, k)): wire(c)
# attach loose pieces to the core with struts, then wire everything that needs power
def bfs(src, goal, ok):
    prev = {c: None for c in src}; q = deque(src)
    while q:
        c = q.popleft()
        if goal(c): return c, prev
        for d in N6:
            e = tuple(int(c[k] + d[k]) for k in range(3))
            if inn(e) and e not in prev and ok(e): prev[e] = c; q.append(e)
    return None, prev
struts = 0
while True:
    _, seen = bfs([(57, 14, 15)], lambda c: False, lambda c: occ[c]); loose = [tuple(c) for c in np.argwhere(occ) if tuple(int(k) for k in c) not in seen]
    if not loose: break
    c, prev = bfs(list(seen), lambda c: occ[c] and c not in seen, lambda c: True)
    while c is not None:
        if not occ[c]: occ[c] = True; typ[c] = 'hull'; struts += 1
        c = prev[c]
COND = {'conduit', 'reactor', 'capacitor', 'engine', 'sensor', 'core', 'turret', 'spinal', 'launcher', 'ring', 'coil', 'foundry', 'decoy', 'oracle'}; wires = 0
react = [c for c in map(lambda c: tuple(int(k) for k in c), np.argwhere(typ == 'reactor'))]
for name in sorted({n for n in own.ravel() if n != '-'}, key=lambda n: (n.startswith('VLS'), n.startswith('TUR'), n)):
    cells = [tuple(int(k) for k in c) for c in np.argwhere(own == name)]
    if typ[cells[0]] not in COND: continue
    _, live = bfs(react, lambda c: False, lambda c: typ[c] in COND)
    if any(c in live for c in cells): continue
    c, prev = bfs(list(live), lambda c: own[c] == name, lambda c: occ[c] and (own[c] == '-' or own[c] == name)); assert c, name
    while c is not None:
        if own[c] == '-' and typ[c] != 'conduit': typ[c] = 'conduit'; wires += 1; arm[c] = 0
        c = prev[c]
P = '''# TITAN, 8 km. Generated by ship/make_titan_design.py from the Blender model. 80 m cells.
name TITAN
cell 80
size %d %d %d
param reactor_w 2e12
param cap_j 4e13
param engine_n 7e12
param gimbal 1
param warp 6e5
param locks 24
param jerk 0.07
param rcs_n 1.2e11
param radar_w 1e11
param tur_j 1.2e12
param tur_w 1.5e11
param slug_v 12000
param slug_kg 40000
param slug_dmg 1600
param slug_kind 3
param spin_v 30000
param spin_kg 2e6
param spin_dmg 40000
param spin_spool 8
param spin_dark 10
param steer 4
param slew 6
param el_max 75
param pivot 28
param muzzle 190
param bow 4150
param radius 4300
param tip 4000
param ammo 2400
param mass_k 1500
param hp_k 40
param hold 120
param sig 6
param heat_j 5e13
param rad_w 1.2e12
param eng_heat 5e11
param m_salvo 48
param m_ammo 960
param m_reload 18
param m_dmg 900
param pd_range 18000
param pd_dps 90
param pd_w 1e10
param field_r 12000
''' % (NX, NY, NZ)
L = []; done = np.zeros_like(occ); order = {}
for y in range(NY):
    for z in range(NZ):
        x = 0
        while x < NX:
            if not occ[x, y, z]: x += 1; continue
            k = (typ[x, y, z], own[x, y, z], arm[x, y, z]); e = x
            while e + 1 < NX and occ[e + 1, y, z] and (typ[e + 1, y, z], own[e + 1, y, z], arm[e + 1, y, z]) == k: e += 1
            L.append((k[1] == '-', k[1].split('_')[0], int(k[1].split('_')[1]) if '_' in k[1] and k[1].split('_')[1].isdigit() else 0, k[1], f'box {k[0]} {k[1]} {x} {e} {y} {y} {z} {z} {k[2]:g}')); x = e + 1
L.sort(key=lambda t: t[:4])
open(D + '/titan.ship', 'w', newline='\n').write(P + '\n'.join(t[4] for t in L) + '\n' + '\n'.join('mount %s %s' % (n, ' '.join('%.4g' % v if abs(v) < 2 else '%.1f' % v for v in (*p, *q))) for n, (p, q) in mounts.items()) + '\n')
print('cells', int(occ.sum()), 'boxes', len(L), 'modules', len({n for n in own.ravel()}) - 1, 'struts', struts, 'wires', wires)
