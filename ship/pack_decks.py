"""What the game must know of the decks before a single room is loaded -> game/godot/models/decks.json; and how the engine is to import rooms.   python ship/pack_decks.py"""
import json, os, glob, re
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, '../game/godot'); L = lambda p: json.load(open(p, encoding='utf8'))
def reach(r, b):          # a view beyond the window belongs to the model, but nobody walks there: such a room must not claim the place (the control room took a third of the reactor hall)
    f = L(os.path.join(G, 'models/interior_%s.json' % r))['floors']; x0, x1, z1 = min(q[0] for q in f), max(q[1] for q in f), max(q[3] for q in f)
    return [x0 - .4 if x0 - b[0] > .6 else b[0], x1 + .4 if b[1] - x1 > .6 else b[1], b[2], z1 + .4 if b[3] - z1 > .6 else b[3], b[4]]
P, F = L(os.path.join(H, 'deck_plan.json')), L(os.path.join(H, 'room_facts.json'))
CRAWL = eval(re.search(r"^CRAWL = (.*)$", open(os.path.join(H, "room_dress.py"), encoding="utf8").read(), re.M).group(1))
FAULT = dict(breaker=('switchgear', 'reactor'), pump=('pumps', 'coolant', 'reactor'), engine=('engine_ctl', 'reactor'), fire=('magazine', 'torpedoes', 'gun'), loader=('missiles', 'torpedoes', 'shell_lift'), arc=('capacitors',), sensor=('sensors', 'radar', 'comms'), server=('servers', 'navcomp', 'comms'), gun=('turret', 'gun')); SHIPS = dict(_ca='spine.ship', _dd='destroyer.ship', _sn='sniper.ship', _cv='carrier.ship')
for SET in ('_dd', '_ca', '_sn', '_cv', '_st', ''):          # every kind of ship with rooms of its own; the big ship last, its rooms are counted below
    P = L(os.path.join(H, 'deck_plan%s.json' % SET)); F2 = dict(F, **(L(os.path.join(H, 'room_facts%s.json' % SET)) if SET else {})); F_ = F2
    rooms = [dict({k: r[k] for k in ('slug', 'deck', 'yaw', 'at', 'door', 'cell', 'side', 'dw', 'name', 'rect')}, box=reach(r['slug'], [F_[r['slug']]['lo'][0], F_[r['slug']]['hi'][0], F_[r['slug']]['lo'][2], F_[r['slug']]['hi'][2], F_[r['slug']]['hi'][1]])) for r in P['rooms']]
    # which room breaks down when it is hit (sim/faults.cpp): the first of these that the ship has. The three smaller ships tell the server where they lie
    has = {r['slug']: r for r in rooms}; fault = {}
    for k, L_ in FAULT.items():
        q = next((s for s in L_ if s in has or s == 'reactor' and not SET), None) or next((s + SET for s in L_ if SET and s + SET in has), None)
        if q: fault[k] = q
    if SET in SHIPS:          # a station has no hull the server could hit
        f = os.path.join(H, '../game/data', SHIPS[SET]); t = open(f, encoding='utf8').read().split('\n# rooms')[0].rstrip('\n') + '\n# rooms: fault, name, place in the hull, reach (written by ship/pack_decks.py)\n'; dx, dy = P.get('shift', 0.), P.get('floor2', 0.)
        for k, q in fault.items(): b = has[q]['rect']; x0, x1, z0, z1 = P['x0'] + b[0] * 6, P['x0'] + b[2] * 6, P['z0'] + b[1] * 6, P['z0'] + b[3] * 6; t += 'room  %-8s %-12s %7.1f %6.1f %6.1f %5.1f\n' % (k, q, (x0 + x1) / 2 + dx, (z0 + z1) / 2, (2 - has[q]['deck']) * 5 + dy + 1.3, max(10, ((x1 - x0) ** 2 + (z1 - z0) ** 2) ** .5 / 2 + 3))
        open(f, 'w', encoding='utf8', newline='\n').write(t)
    json.dump(dict(fault=fault, pre=P.get('pre', 'deck'), stairs=P.get('stairs', 'stairs'), low=P.get('low', 4), bridge=P.get('bridge', ''), reactor=P.get('reactor', ''), cell=P['cell'], x0=P['x0'], z0=P['z0'], high=P['high'], names=P['names'], rooms=rooms, tower=P['tower'], crawl=[] if SET else CRAWL, y=[d['y'] for d in P['decks']], sees=[d['sees'] for d in P['decks']]), open(os.path.join(G, 'models/decks%s.json' % SET), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
# no tangents, levels of detail or shadow copies: rooms are lit from their light map and seen from close by
glb = open(os.path.join(G, 'models/interior_wc.glb.import'), encoding='utf8').read().split('[params]')[1]; png = open(os.path.join(G, 'textures/interior_wc.png.import'), encoding='utf8').read().split('[params]')[1]
for k, v in (('meshes/ensure_tangents', 'false'), ('meshes/generate_lods', 'false'), ('meshes/create_shadow_meshes', 'false')): glb = re.sub(k + '=.*', k + '=' + v, glb)
png = png.replace('detect_3d/compress_to=1', 'detect_3d/compress_to=0').replace('compress/mode=0', 'compress/mode=2').replace('high_quality=false', 'high_quality=true'); n = 0          # BC7/ASTC: a third of the memory, off by .6 of 255
from PIL import Image; import numpy as np; os.makedirs(os.path.join(G, 'textures/half'), exist_ok=True)
for f in glob.glob(os.path.join(G, 'textures/interior_*.png')):          # the finest light maps once more at half the size, for tablets
    h = os.path.join(G, 'textures/half', os.path.basename(f)); im = Image.open(f)
    if im.size[0] <= 2048 or 'deck' in f or os.path.exists(h) and os.path.getmtime(h) > os.path.getmtime(f): continue
    a = np.asarray(im.convert('RGB'), np.float32) ** 2; a = np.sqrt((a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4); Image.fromarray((a + np.random.default_rng(1).random(a.shape, np.float32)).clip(0, 255).astype(np.uint8)).save(h)
    if not os.path.exists(h + '.import'): open(h + '.import', 'w', encoding='utf8', newline='\n').write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]' + png)
    n += 1
for f in glob.glob(os.path.join(G, 'textures/half/interior_*.png.import')) + [os.path.join(G, 'textures/interior_%s.png.import' % s) for s in ('bridge', 'reactor')]:
    a, b = open(f, encoding='utf8').read().split('[params]'); b2 = b.replace('compress/mode=0', 'compress/mode=2').replace('high_quality=false', 'high_quality=true')
    if b != b2: open(f, 'w', encoding='utf8', newline='\n').write(a + '[params]' + b2); n += 1
for f in glob.glob(os.path.join(G, 'models/interior_*.glb')):
    s = os.path.basename(f)[9:-4]
    if s in ('bridge', 'corridor', 'reactor', 'parts', 'crew'): continue
    q = png
    for p, imp, body in ((f + '.import', 'scene', glb), (os.path.join(G, 'textures/interior_%s.png.import' % s), 'texture', q)):
        old = open(p, encoding='utf8').read() if os.path.exists(p) else ''
        if old.split('[params]')[-1].strip() == body.strip(): continue
        uid = re.search(r'uid=.*', old); open(p, 'w', encoding='utf8', newline='\n').write('[remap]\n\nimporter="%s"\n%s%s\n[params]%s' % (imp, 'type="PackedScene"\nimporter_version=1\n' if imp == 'scene' else 'type="CompressedTexture2D"\n', uid.group(0) + '\n' if uid else '', body)); n += 1
print('rooms', len(rooms), 'import settings written', n)
