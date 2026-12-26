"""Obstacles for what one could walk through: takes the places that tests/walls.gd found in all ships and writes small boxes in the axes of each room -> game/godot/models/solid.json
python ship/room_solid.py FOLDERS...      (adds to what is there; START=1 begins anew)"""
import json, os, sys, collections
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/godot/models/solid.json'); G = .1
# cloth and doors that people do walk through: the curtains of the cabins and showers, the strips of the cold store, the shower doors
EASY = dict(officers=((4.5, 4.75), (6.65, 6.85)), decon=((9.95, 10.25),), pantry=((5.85, 6.05),), laundry=((6.0, 6.4),))
old = {} if os.environ.get('START') or not os.path.exists(O) else json.load(open(O)); C = collections.defaultdict(set)
for d in sys.argv[1:]:
    for w, L in json.load(open(os.path.join(d, 'pts.json'))).items():
        s = w.split('/')[0]
        for x, z, h, _ in L:
            if any(a < z < b for a, b in EASY.get(s, ())): continue
            if abs(x) < .5 and z < .9: print('IN THE DOORWAY', w, x, z); continue          # a fault of the model, not something to bump into
            C[s, round(h * 2) / 2].add((int(x // G), int(z // G)))
n = 0
for (s, h), S in sorted(C.items()):
    S = set(S)
    while S:          # the longest strip first
        best = None
        for c in S:
            for d in ((1, 0), (0, 1)):
                if (c[0] - d[0], c[1] - d[1]) in S: continue
                k = 1
                while (c[0] + d[0] * k, c[1] + d[1] * k) in S or (c[0] + d[0] * (k + 1), c[1] + d[1] * (k + 1)) in S or (c[0] + d[0] * (k + 2), c[1] + d[1] * (k + 2)) in S: k += 1
                if best is None or k > best[0]: best = (k, c, d)
        k, c, d = best; a = (c[0] + d[0] * (k - 1), c[1] + d[1] * (k - 1)); S -= {(c[0] + d[0] * i, c[1] + d[1] * i) for i in range(k)}
        old.setdefault(s, []).append([round(c[0] * G + .02, 2), round((a[0] + 1) * G - .02, 2), round(c[1] * G + .02, 2), round((a[1] + 1) * G - .02, 2), h - .4, h + .4]); n += 1
json.dump(old, open(O, 'w'), separators=(',', ':')); print(n, 'boxes,', {k: len(v) for k, v in old.items()})
