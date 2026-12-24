"""Reads the photographs of room_run.sh and trims each room's lamps in room_gain.json so that all are equally light, except those meant to be dark:  python room_light.py PHOTODIR [all]"""
import glob, json, os, re, sys
import numpy as np
from PIL import Image
AIM = 82; MOOD = dict(medbay=105, surgery=105, warpfield=105, wc_women=98, nano=92, navcomp=92, blackbox=46, memorial=30, servers=32, decoys=20, radar=42, dome=42, engine_ctl=55, warpcoil=58, cargo=62, stores=62, pods=55, turret=66, suits=66)
here = os.path.dirname(os.path.abspath(__file__)); g = os.path.join(here, 'room_gain.json'); G = json.load(open(g)) if os.path.exists(g) else {}; F = {}
for f in glob.glob(sys.argv[1] + '/*_[0-9].png'): F.setdefault(re.match(r'(.*)_\d', os.path.basename(f))[1], []).append(f)
redo = []
for n, fs in sorted(F.items()):
    m = float(np.mean([np.median(np.asarray(Image.open(f).convert('L').resize((160, 90)))) for f in fs])); t = MOOD.get(n, AIM)
    if abs(m - t) > 12: k = float(np.clip(2 ** ((t - m) / 30), .4, 3.)); G[n] = round(G.get(n, 1.) * k, 2); redo.append(n)
    print('%-12s %4d of %d  x%.2f' % (n, m, t, G.get(n, 1.)))
json.dump(G, open(g, 'w'), indent=0, sort_keys=True); print('REDO', *redo)
