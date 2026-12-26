"""Finished rooms whose doorway is closed by something that does not slide: the back of the leaf that was modelled shut (pump, engine, coolant and radiator rooms), and the pillar in the middle of
the sniper's reactor room. Takes it out of the model without baking the light again; does nothing where it has been done.   python ship/room_doors.py"""
import json, struct, os
import numpy as np
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/godot/models')
def each(n):
    p = os.path.join(M, 'interior_%s.glb' % n); raw = bytearray(open(p, 'rb').read()); J = struct.unpack('<I', raw[12:16])[0]; j = json.loads(raw[20:20 + J]); base = 28 + J; L = []
    where = lambda i: base + j['bufferViews'][j['accessors'][i]['bufferView']].get('byteOffset', 0) + j['accessors'][i].get('byteOffset', 0)
    for nd in j['nodes']:
        if 'mesh' not in nd or 'Slide' in nd.get('name', ''): continue
        for q in j['meshes'][nd['mesh']]['primitives']:
            a, b = j['accessors'][q['attributes']['POSITION']], j['accessors'][q['indices']]; t = {5125: np.uint32, 5123: np.uint16}[b['componentType']]
            V = np.ndarray((a['count'], 3), np.float32, raw, where(q['attributes']['POSITION'])); I = np.ndarray((b['count'] // 3, 3), t, raw, where(q['indices'])); L.append((V, I, np.array(nd.get('translation', (0, 0, 0)), np.float32)))
    return p, raw, L
def gone(L, lo, hi):          # triangles wholly inside a box shrink to a point
    n = 0
    for V, I, o in L:
        T = V[I] + o; k = ((T >= lo) & (T <= hi)).all((1, 2)) & (I[:, 0] != I[:, 1]); I[k] = I[k][:, :1]; n += int(k.sum())
    return n
if __name__ == '__main__':
    for r in ('pumps', 'engine_ctl', 'coolant', 'radiator'):
        p, raw, L = each(r); n = gone(L, (-.7125, .0, -.345), (.7125, 2.21, -.272))
        if n: open(p, 'wb').write(raw)
        print(r, n, 'triangles of a leaf that stayed shut')
    for r in ('stairs_cv', 'stairs_st'):          # a wall panel ran on across the door of the top floor
        p, raw, L = each(r); n = gone(L, (-.6, 5.0, -.01), (.6, 7.12, .045))
        if n: open(p, 'wb').write(raw)
        print(r, n, 'triangles of a panel across the door')
    for r in ('wc_men', 'wc_women'):          # the passage has a wider hole (1.32 m) than the room (1 m): its jambs reach out to the edge, or one looks behind the tiles
        p, raw, L = each(r); m = 0
        for V, I, o in L:
            x = V[:, 0] + o[0]; z = V[:, 2] + o[2]; k = (np.abs(x) > .54) & (np.abs(x) < .565) & (z < -.23) & (z > -.26) & (V[:, 1] + o[1] < 2.17); V[k, 0] = np.sign(x[k]) * .70 - o[0]; m += int(k.sum())
        if m: open(p, 'wb').write(raw)
        print(r, m, 'points of the jambs')
    p, raw, L = each('reactor_sn'); n = gone(L, (-.125, -.001, -.004), (.125, 2.22, .205)); m = 0          # stripe, bolts and foot; the pillar itself now ends on the lintel
    for V, I, o in L:
        T = V[I] + o; k = (np.abs(T[..., 0]) < .125).all(1) & (T[..., 2] > -.001).all(1) & (T[..., 2] < .185).all(1) & (T[..., 1].min(1) < 2.) & (T[..., 1].max(1) > 2.22); q = np.unique(I[k]); q = q[V[q, 1] + o[1] < 2.]; V[q, 1] = 2.2 - o[1]; m += len(q)
    if n or m: open(p, 'wb').write(raw)
    print('reactor_sn', n, 'triangles,', m, 'points')
