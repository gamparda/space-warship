"""room_dark.py [NAMES...]: faces of the finished rooms that are black although what lies round them, facing the same way, is lit: seen as cracks and flecks."""
import json, struct, sys, os, glob
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS = None; G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game', 'godot')


def load(s):
    b = open(f'{G}/models/interior_{s}.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); D = b[28 + n:]; O = []
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a['componentType']]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]
        return np.frombuffer(D, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        for p in J['meshes'][nd['mesh']]['primitives']:
            m = J['materials'][p['material']]['name'] if 'material' in p else ''; a = p['attributes']; l = a.get('TEXCOORD_1', a.get('TEXCOORD_0'))
            if m in ('void', 'lamp', 'glow', 'red', 'mirror', 'water', 'sign', 'mark', 'note') or l is None: continue
            I = acc(p['indices']).reshape(-1, 3); O.append((acc(a['POSITION'])[I] + np.array(nd.get('translation', (0, 0, 0)), np.float32), acc(l)[I], np.full(len(I), hash(m) % 997), [m] * len(I)))
    return [np.concatenate([o[k] for o in O]) for k in range(3)] + [sum((o[3] for o in O), [])]


def free(P, c, n, far=.30):
    """open to the room, not within a cupboard or between two plates: enough of the rays that leave it get away"""
    lo, hi = P.min(1), P.max(1); K = P[((lo < c + far) & (hi > c - far)).all(1)]; r = np.random.default_rng(1).normal(size=(24, 3)); r /= np.linalg.norm(r, axis=1)[:, None]; r = np.where((r @ n)[:, None] < 0, -r, r); o = c + n * .0012; away = 0
    e1, e2 = K[:, 1] - K[:, 0], K[:, 2] - K[:, 0]
    for d in r:
        h = np.cross(d, e2); a = (e1 * h).sum(1); f = np.where(abs(a) > 1e-12, 1 / np.where(a == 0, 1, a), 0); q = o - K[:, 0]; u = f * (q * h).sum(1); g = np.cross(q, e1); v = f * (g @ d); t = f * (e2 * g).sum(1); away += not ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < far)).any()
    return away >= 9


def look(s):
    P, U, _, M = load(s); im = np.asarray(Image.open(f'{G}/textures/interior_{s}.png').convert('RGB')); H, W = im.shape[:2]; c = P.mean(1); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ar = np.linalg.norm(n, axis=1) / 2; n /= np.maximum(ar * 2, 1e-12)[:, None]
    q = np.stack([U.mean(1)] + [U[:, k] * .8 + U.mean(1) * .2 for k in range(3)], 1); L = im[np.clip((q[..., 1] * H).astype(int), 0, H - 1), np.clip((q[..., 0] * W).astype(int), 0, W - 1), 0].max(1).astype(float); big = ar > 2e-5
    dark = np.nonzero(big & (L < 6))[0]; dark = dark[ar[dark] < .02]; ok = np.nonzero(big & (L >= 6))[0]; M_ = np.array(M); T = cKDTree(c[ok]); d, j = T.query(c[dark], k=12, distance_upper_bound=.06); j = np.minimum(j, len(ok) - 1); w = np.isfinite(d) & ((n[ok[j]] * n[dark][:, None]) .sum(-1) > .8) & (M_[ok[j]] == M_[dark][:, None]); m = np.where(w, L[ok[j]], 0).max(1); bad = dark[m > 70]; bad = bad[[free(P, c[i], n[i]) for i in bad]] if len(bad) else bad
    if ar[bad].sum() > .0004: k = np.argsort(-ar[bad])[:3]; return '%-12s %5d dark, %6.1f cm2:  %s' % (s, len(bad), ar[bad].sum() * 1e4, '  '.join('%s (%.2f %.2f %.2f) %.1f' % (M[i], *c[i], ar[i] * 1e4) for i in bad[k]))


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    N = sys.argv[1:] or sorted(os.path.basename(f)[9:-4] for f in glob.glob(f'{G}/models/interior_*.glb') if os.path.exists(f'{G}/textures/' + os.path.basename(f)[:-4] + '.png'))
    with ProcessPoolExecutor(10) as X: [print(r, flush=True) for r in X.map(look, N) if r]
