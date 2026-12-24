"""Which lines of a room's script spend the triangles:  blender -b --factory-startup --python room_spent.py -- ../game/godot/models room_NAME.py"""
import sys, os, runpy, collections
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); f = os.path.join(here, sys.argv[-1]); sys.argv.insert(1, f); os.environ['COUNT'] = '1'
import room_kit; C = collections.Counter(); old = room_kit.Room.add
def add(s, vs, fs, *a, **k):
    g = sys._getframe(1)
    while g and os.path.basename(g.f_code.co_filename) != os.path.basename(f): g = g.f_back
    C[g.f_lineno if g else 0] += sum(len(q) - 2 for q in fs); return old(s, vs, fs, *a, **k)
room_kit.Room.add = add
if 'BARE' in os.environ: room_kit.bake = lambda *a, **k: None
try: runpy.run_path(f, run_name='__main__')
finally:
    L = open(f, encoding='utf8').read().split('\n')
    for l, n in C.most_common(16): print('SPENT %7d line %3d  %s' % (n, l, L[l - 1].strip()[:105]))
    print('SPENT total', sum(C.values()))
