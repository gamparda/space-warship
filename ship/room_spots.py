"""Where one can walk to in a room: every 75 cm from the door on, as [x, height of the floor, z]. A: the measures of the room (floors, blocks, posts)."""
import json, os, math
SOLID = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/godot/models/solid.json')))
def spots(n, A):
    B = A['blocks'] + SOLID.get(n, []); P = A['posts']
    def ok(x, z):
        f = [q for q in A['floors'] if q[0] <= x <= q[1] and q[2] <= z <= q[3]]
        if not f or any(b[0] - .28 < x < b[1] + .28 and b[2] - .28 < z < b[3] + .28 for b in B) or any(math.hypot(x - p[0], z - p[1]) < p[2] + .28 for p in P): return None
        q = f[0]; t = ((x - q[0]) / (q[1] - q[0]) if len(q) > 6 and q[6] == 'x' else (z - q[2]) / (q[3] - q[2])); return max(a[4] + (a[5] - a[4]) * (t if len(a) > 6 else 0) for a in f)
    h = .25; S = {(0, 4): 0.}; T = [(0, 4)]
    while T:
        c = T.pop()
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            e = (c[0] + d[0], c[1] + d[1])
            if e in S or len(S) > 20000: continue
            y = ok(e[0] * h, e[1] * h)
            if y is not None: S[e] = y; T.append(e)
    return [(x * h, y, z * h) for (x, z), y in S.items() if x % 3 == 0 and z % 3 == 0]
