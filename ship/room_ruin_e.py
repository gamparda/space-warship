"""The ship that stood on its head: she broke in two and came to rest upside down on a rock. One walks on her ceiling between the lamps; the tables hang overhead, and what was loose lies at one's feet. Somebody lived here afterwards, and knotted a ladder up to the hatch in the floor.
blender -b --factory-startup --python room_ruin_e.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ruin_kit2 import *
from mathutils import noise
R = Room(105); A = R.A; g = random.Random(31); SAGE, BONE, NAVE, RUST = (.25, .33, .29), (.68, .66, .57), (.10, .15, .20), (.42, .16, .05)
A['tone'] = dict(glow=[.42, 1., .36, 1.]); A['gain'] = 1.7
class over(put):
    """the old way up: whatever is built inside hangs from its floor overhead; it stands in nobody's way"""
    def __init__(s, R, H, y=0.): super().__init__(R, Matrix.Translation((0, y + H, 0)) @ Matrix.Rotation(pi, 4, 'Z')); s.n = None
    def __enter__(s): s.n = {k: len(s.R.A[k]) for k in ('blocks', 'posts', 'floors')}; super().__enter__()
    def __exit__(s, *a):
        super().__exit__(*a)
        for k, n in s.n.items(): del s.R.A[k][n:]
# ---------------------------------------------------------------- small things that fell
def plate(p, r=.11, tint=(.9, .9, .86), rot=None):
    M_ = rot or turned(g.uniform(0, 360), g.uniform(-4, 4), g.uniform(-4, 4)); R.lathe(p, M_ @ Y, [(r * .55, 0), (r * .62, .004), (r, .018), (r * .99, .021), (r * .6, .008), (0, .007)], 'ceramic', tint, 22, caps=(True, False))
def shard(p): M_ = turned(g.uniform(0, 360), g.uniform(-25, 25), 0); s = g.uniform(.02, .06); q = [M_ @ V((math.cos(t) * s * g.uniform(.5, 1), 0, math.sin(t) * s * g.uniform(.5, 1))) for t in (0, 1.6, 3.0, 4.6)]; R.loft([[V(p) + a for a in q], [V(p) + a + Y * .005 for a in q]], 'ceramic', (.9, .9, .86))
def fork(p, yaw, kind=0):
    with put(R, at(*p, yaw)):
        R.box((-.05, .004, 0), (.11, .003, .012), 'steel', r=0); R.box((.02, .004, 0), (.05, .003, .007), 'steel', r=0)
        if kind == 0: R.box((.055, .005, 0), (.03, .003, .022), 'steel', r=0); [R.box((.085, .005, -.009 + i * .006), (.035, .002, .003), 'steel', r=0) for i in range(4)]
        elif kind == 1: R.lathe((.07, .002, 0), Y, [(.012, 0), (.022, .006), (.0, .003)], 'steel', n=12, sx=1.5, caps=(True, False))
        else: R.box((.085, .004, .002), (.09, .002, .018), 'steel', r=0)
def tin(p, lying=False, tint=None, r=.04, h=.11, yaw=0., open_=False):
    t = tint or g.choice(((.55, .06, .03), (.08, .22, .30), (.60, .42, .08), (.18, .30, .12), (.5, .5, .47))); a = turned(yaw) @ X if lying else Y; o = V(p) + (Y * r if lying else V((0, 0, 0)))
    R.lathe(o, a, [(r * .94, 0), (r, .003), (r, .008), (r * .97, .010), (r * .97, h - .010), (r, h - .008), (r, h - .002), (r * .95, h)], 'steel', (.8, .8, .78), 18, caps=(True, not open_)); R.lathe(o, a, [(r * .985, .014), (r * .985, h - .014)], 'cloth', t, 18, caps=(False, False)); R.lathe(o, a, [(r * .99, h * .42), (r * .99, h * .62)], 'cloth', (.95, .9, .75), 18, caps=(False, False))
    if open_: R.lathe(o, a, [(r * .94, h), (r * .92, h * .25), (0, h * .25)], 'steel', (.35, .3, .25), 18, caps=(False, False))
def pot(p, r=.13, h=.13, yaw=0., rot=None):
    M_ = rot or turned(yaw); a = M_ @ Y; R.lathe(p, a, [(r * .9, 0), (r, .012), (r, h), (r * 1.04, h + .004), (r * .97, h + .004), (r * .95, .014), (0, .012)], 'steel', (.62, .62, .6), 28, caps=(True, False)); R.box(V(p) + M_ @ V((r + .10, h * .85, 0)), (.20, .012, .024), 'plastic', DARK, .004, M_)
def traylet(p, yaw=0., rot=None, tint=(.62, .30, .10)):
    M_ = rot or turned(yaw); p = V(p); R.box(p, (.42, .008, .30), 'plastic', tint, .003, M_); [R.box(p + M_ @ V(c), s, 'plastic', tint, .002, M_) for c, s in (((0, .010, .147), (.42, .018, .008)), ((0, .010, -.147), (.42, .018, .008)), ((.207, .010, 0), (.008, .018, .30)), ((-.207, .010, 0), (.008, .018, .30)))]
def book(p, yaw, tint, open_=False):
    with put(R, at(*p, yaw)):
        if open_: [R.box((s * .075, .012, 0), (.15, .014, .21), 'cloth', PAPER_, .003, turned(0, 0, s * -7)) for s in (-1, 1)]; [R.box((s * .078, .004, 0), (.16, .003, .22), 'plastic', tint, 0, turned(0, 0, s * -2)) for s in (-1, 1)]; [R.box((s * .075, .0205 , -.08 + i * .02), (.10, .0008, .004), 'plastic', (.15, .15, .16), 0, turned(0, 0, s * -7)) for s in (-1, 1) for i in range(8)]
        else: R.box((0, .016, 0), (.15, .032, .21), 'plastic', tint, .003); R.box((.004, .016, 0), (.146, .024, .214), 'cloth', PAPER_, 0)
def boot(p, yaw, lying=False, tint=(1.6, 1.5, 1.4)):
    with put(R, at(*p, yaw) if not lying else at(p[0], p[1] + .055, p[2], yaw, 0, 88)): R.loft([ring((.045, y, 0), a, b, 20, 2.8) for y, a, b in ((0, .150, .052), (.022, .155, .055), (.032, .150, .052), (.075, .125, .048), (.105, .085, .046))], 'rubber', tint); R.loft([ring((x, y, 0), a, b, 18, 2.2) for x, y, a, b in ((-.02, .07, .075, .048), (-.025, .16, .062, .05), (-.028, .27, .066, .055), (-.028, .30, .070, .058))], 'rubber', tint)
def knob(p, r=.018, tint=(.62, .5, .3)): R.lathe(V(p) - Y * r * 1.2, Y, [(r * .5, 0), (r, r * .6), (r * 1.1, r * 1.2), (r, r * 1.8), (r * .5, r * 2.4)], 'cloth', tint, 9)
def stick(p, d, on=True): p, d = V(p), V(d).normalized(); R.cyl(p, p + d * .16, .009, 'glow' if on else 'plastic', WHITE if on else (.2, .3, .15), 10); R.cyl(p + d * .16, p + d * .185, .011, 'plastic', DARK, 10)
# ================================================================ I. the mess, overhead
AX, AZ, AH = 4.2, 7.6, 2.75; HAT = (2.35, 5.35)          # the hatch, world x and z
with over(R, AH):
    hx, hz = -HAT[0], HAT[1]; FT = (4.2, 4.0, 3.4)
    for x0, x1, z0, z1 in ((-AX, AX, 0, hz - .48), (-AX, AX, hz + .48, AZ), (-AX, hx - .48, hz - .48, hz + .48), (hx + .48, AX, hz - .48, hz + .48)): R.deck(x0, x1, z0, z1, 0, 'rubber', tint=FT)
    chamber(R, -AX, AX, 0, AZ, AH, [(.12, .95, SAGE, 'paint'), (1.05, 1.95, BONE, 'paint'), (1.95, AH, BONE, 'paint')], dict(near=[(0, 1.02, AH - 2.12, AH)], far=[(0, 4.6, .35, AH)], right=[(2.4, 1.0, 0, 2.1)]), w=1.05, ceil=None, seed=11, gone=.07, slack=.05, rail=(1.0, .09, RUST), skirt=(.55, .55, .53), keep=dict(near=[(-1.2, 1.2)]))
    for z in (2.55, 5.1): [rib(R, s * (AX - .02), z, (-s, 0, 0), AH, NAVE, .2, .14) for s in (-1, 1)]
    # tables with their benches, bolted to the deck
    def mess(x, z, broken=False):
        R.box((x, .74, z), (.80, .045, 1.75), 'plastic', (.78, .74, .62), .014); R.box((x, .74, z), (.82, .025, 1.77), 'steel', (.8, .8, .78), .006)
        for e in (-.55, .55): R.cyl((x, .02, z + e), (x, .72, z + e), .045, 'steel', (.75, .75, .72), 16); R.lathe((x, 0, z + e), Y, [(.15, 0), (.15, .012), (.06, .03)], 'steel', n=20); bolts_(x, z + e); R.box((x, .70, z + e), (.62, .03, .10), 'steel', (.6, .6, .58), .004)
        for s in (-1, 1):
            if broken and s > 0: continue
            R.box((x + s * .72, .44, z), (.30, .05, 1.70), 'plastic', (.46, .15, .05), .018); [R.box((x + s * .72, .21, z + e), (.06, .42, .22), 'paint', NAVE, .006) for e in (-.6, .6)]
    def bolts_(x, z): [bolt(R, (x + math.cos(a) * .12, .012, z + math.sin(a) * .12), Y, .010) for a in (.8, 2.4, 3.9, 5.5)]
    mess(-1.55, 2.6); mess(1.45, 2.4, True); mess(1.55, 5.75); 
    with put(R, at(2.45, .16, 2.55, 0, 13, 9)): R.box((0, .24, 0), (.30, .05, 1.70), 'plastic', (.46, .15, .05), .018); R.box((0, .06, -.6), (.06, .36, .22), 'paint', NAVE, .006); R.box((0, .06, .6), (.06, .36, .22), 'paint', NAVE, .006)          # holds by one bolt
    traylet((-1.5, .775, 2.3), 12); plate((-1.5, .785, 2.3)); C.mug(R, -1.75, .766, 2.7, RUST, False)          # one tray had a magnet
    # the galley along the wall
    GZ0, GZ1 = 3.2, 7.0; gx = -AX + .34
    R.box((gx, .45, (GZ0 + GZ1) / 2), (.62, .82, GZ1 - GZ0), 'paint', (.44, .46, .43), .006); R.box((gx + .01, .885, (GZ0 + GZ1) / 2), (.68, .04, GZ1 - GZ0 + .04), 'steel', (.9, .9, .88), .008)
    for i in range(6):
        z = GZ0 + .32 + i * .633; op = i in (1, 4)
        if not op: R.box((gx + .322, .46, z), (.02, .72, .60), 'paint', SAGE, .005); R.box((gx + .342, .62, z + .22), (.022, .14, .02), 'steel', r=.005)
        else: R.box((gx + .312, .46, z), (.01, .72, .60), 'rubber', BLACK, 0); M_ = turned(-95 - i * 6); R.box(V((gx + .33, .46, z - .29)) + M_ @ V((0, 0, .29)), (.02, .72, .58), 'paint', SAGE, .005, M_); R.box((gx + .318, .44, z), (.01, .02, .58), 'steel', r=0)
    R.box((gx, .90, 4.0), (.44, .02, .52), 'steel', (.5, .5, .48), .004); R.box((gx, .912, 4.0), (.36, .004, .44), 'rubber', (1.4, 1.4, 1.4), 0); R.pipe([(gx - .24, .90, 4.0), (gx - .24, 1.22, 4.0), (gx - .02, 1.22, 4.0), (gx - .02, 1.12, 4.0)], .014, 'steel', n=12, bend=.07)
    [R.lathe((gx + a, .905, 5.6 + b), Y, [(.10, 0), (.10, .012), (.085, .014), (0, .013)], 'rubber', (1.3, 1.3, 1.3), 24) for a in (-.14, .14) for b in (-.15, .15)]
    R.box((gx - .10, 1.72, (GZ0 + GZ1) / 2), (.40, .62, GZ1 - GZ0), 'paint', (.44, .46, .43), .006)
    for i in range(6):
        z = GZ0 + .32 + i * .633
        if i in (0, 2, 3): R.box((gx + .105, 1.72, z), (.006, .56, .58), 'rubber', BLACK, 0); M_ = turned(-70 - i * 14); R.box(V((gx + .11, 1.72, z - .29)) + M_ @ V((0, 0, .29)), (.018, .56, .58), 'paint', BONE, .005, M_)
        else: R.box((gx + .11, 1.72, z), (.018, .56, .59), 'paint', BONE, .005); R.box((gx + .13, 1.52, z + .2), (.02, .10, .02), 'steel', r=.005)
    R.lathe((gx - .02, .905, 6.6), Y, [(.13, 0), (.15, .02), (.15, .36), (.12, .42), (.03, .45), (.03, .48)], 'steel', (.85, .85, .8), 28); R.pipe([(gx + .12, 1.0, 6.6), (gx + .20, 1.0, 6.6), (gx + .20, .95, 6.6)], .012, 'steel', n=8, bend=.03)
    # what hung on the walls hangs on
    R.sign('w_mess_0', (0, 2.35, AZ - .03), (0, 0, -1), w=.5) if False else None; text(R, '식 당', (2.6, 1.62, .026), Z, .20, RUST, 'paint'); vent(R, (-2.6, 2.3, .026), .9, .28) if False else C.vent(R, (-2.6, 2.32, .028), .9, .26); C.handset(R, 1.25, 1.45, .026); extinguisher(R, (-1.45, .4, .026), Z)
    R.box((3.0, 1.55, AZ - .045), (.9, .62, .04), 'plastic', DARK, .008) if False else None
    # the door that led further: its sill hangs in the air now
    gate(R, 2.4, AX - .02, AX + .16, 1.0, 2.1, NAVE, (True, False), 'z'); R.box((AX + .10, 1.05, 2.4), (.05, 2.1, 1.02), 'paint', (.42, .43, .40), .006); R.box((AX + .07, 1.45, 2.4), (.012, .5, .32), 'steel', r=.003); R.box((AX + .062, 1.45, 2.4), (.006, .43, .26), 'plastic', (.03, .04, .05), 0); R.box((AX + .06, 1.02, 2.72), (.03, .20, .05), 'steel', r=.006); hazard(R, (AX + .069, 2.9), (AX + .069, 1.9), .35, (-1, 0, 0)) if False else None
    # what ran under the ceiling is at our feet now: a duct and a tray of cables along the sides
    C.duct(R, (AX - .28, AH - .20, .15), (AX - .28, AH - .20, 7.4), .17, (.62, .62, .6)); [R.box((AX - .28, AH - .19, z), (.40, .38, .03), 'steel', r=.004) for z in (1.4, 3.6, 6.4)]
    C.tray(R, (-AX + 1.02, AH - .10, .3), (-AX + 1.02, AH - .10, 3.0), .26, 7, 4, .10)
[R.block(*b) for b in ((-AX, -AX + .50, 0, AZ), (AX - 1.18, AX - .86, .2, 3.05))]
# the ceiling one walks on
def ground(x0, x1, z0, z1, y, tint, lit, dead):
    nx, nz = round((x1 - x0) / .6), round((z1 - z0) / 1.2); p, q = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx):
        for j in range(nz):
            a, c = x0 + i * p, z0 + j * q; f = g.uniform(.66, 1.05); t = tuple(k * f for k in tint); s = (i, j) in lit; d = (i, j) in dead
            if s or d: R.box((a + p / 2, y + .001, c + q / 2), (p - .03, .012, q - .03), 'lamp' if s else 'plastic', WHITE if s else (.42, .42, .38), 0); [R.box((a + p / 2, y + .010, c + q * k), (p - .04, .010, .008), 'steel', r=0) for k in (.2, .4, .6, .8)]; s and A['lamps'].append([a + p / 2, y + .02, c + .1, a + p / 2, y + .02, c + q - .1, round(p / 2 - .03, 3), 0, 1, 0])
            else: h = g.uniform(-.0015, .003); R.quad((a, y + h, c), (a, y + h, c + q), (a + p, y + h, c + q), (a + p, y + h, c), 'panel', t)
    for i in range(nx + 1): R.box((min(max(x0 + i * p, x0 + .012), x1 - .012), y + .004, (z0 + z1) / 2), (.024, .012, z1 - z0), 'steel', (.72, .72, .70), 0)
    for j in range(nz + 1): R.box(((x0 + x1) / 2, y + .003, min(max(z0 + j * q, z0 + .012), z1 - .012)), (x1 - x0, .012, .024), 'steel', (.72, .72, .70), 0)
ground(-AX, AX, 0, AZ, 0, (.92, .90, .82), {(9, 1), (10, 3)}, {(4, 1), (4, 4), (9, 4), (4, 2), (12, 5), (1, 5)}); R.floor(-AX, AX, .02, AZ); R.floor(-.5, .5, -.4, .1)
surround(R, 'x', 0, -.22, .02, 1.0, 2.1, ORANGE); leaf(R, 'SlideA', 'x', 0, -.10, 1.0, 2.1, (.62, .60, .52), ORANGE); [hazard(R, (s * .62 - .10, .0), (s * .62 + .10, .0), 1.0, (0, 0, 1)) if False else None for s in (-1, 1)]; text(R, '여기로 들어왔다', (1.05, 1.62, .03), Z, .075, (.9, .9, .85), 'paint', turn=-3)          # cut by those who came later
for i in range(26): a = i / 26 * 2 * pi; q = V((math.cos(a) * .78, 1.12 + math.sin(a) * 1.16, .030)); q.y > .1 and R.box(q, (g.uniform(.05, .12), g.uniform(.03, .07), .006), 'steel', (.16, .13, .11), .002, turned(0, 0, g.uniform(0, 180)))          # slag of the cut
# --- the hatch, its shaft and the ladder
hx, hz = HAT; R.wall((hx - .48, hz - .48), (hx + .48, hz - .48), AH, AH + 1.5, 'paint', (.42, .44, .42)); R.wall((hx + .48, hz - .48), (hx + .48, hz + .48), AH, AH + 1.5, 'paint', (.42, .44, .42)); R.wall((hx + .48, hz + .48), (hx - .48, hz + .48), AH, AH + 1.5, 'paint', (.42, .44, .42)); R.wall((hx - .48, hz + .48), (hx - .48, hz - .48), AH, AH + 1.5, 'paint', (.42, .44, .42)); R.deck(hx - .48, hx + .48, hz - .48, hz + .48, AH + 1.5, 'steel', False)
for a, b in (((0, -.48), (1.08, .10)), ((0, .48), (1.08, .10)), ((-.48, 0), (.10, 1.08)), ((.48, 0), (.10, 1.08))): R.box((hx + a[0] * 1.06, AH - .015, hz + a[1] * 1.06), (b[0], .05, b[1]), 'paint', YEL, .006)
R.lamp((hx - .3, AH + 1.2, hz + .47), (hx + .3, AH + 1.2, hz + .47), (0, 0, -1), .16); R.lathe((hx, AH + 1.5, hz), (0, -1, 0), [(.30, 0), (.30, .03), (.05, .04), (.05, .10)], 'steel', n=26); R.pipe([(hx + math.cos(t) * .2, AH + 1.40, hz + math.sin(t) * .2) for t in (i * pi / 12 for i in range(25))], .014, 'paint', RED, 8, bend=.01, k=1)
M_ = turned(0, 0, 0); R.box((hx + .50, AH - .52, hz), (.05, .90, .90), 'paint', (.42, .44, .42), .02, turned(0, 0, -7)); R.box((hx + .47, AH - .55, hz), (.03, .60, .60), 'steel', (.6, .6, .58), .01, turned(0, 0, -7))          # its lid hangs down
lx = lambda y: hx - .06 + .05 * math.sin(y * 1.7); lz = lambda y: hz + .10 * math.sin(y * 1.1 + .6) - .05
for s in (-1, 1): R.pipe([(lx(y) + s * (.20 + .012 * math.sin(y * 9)), y, lz(y)) for y in (.05 + i * .16 for i in range(26))], .013, 'cloth', (.70, .60, .42) if s < 0 else (.50, .53, .58), 8, bend=.03, k=2)
for i in range(11):
    y = .30 + i * .33; c = V((lx(y), y, lz(y))); q = g.uniform(-.02, .02); k = i % 4
    if k == 0: R.cyl(c + V((-.27, q, 0)), c + V((.27, -q, 0)), .016, 'steel', (.8, .8, .78), 12)
    elif k == 1: R.box(c, (.52, .022, .075), 'paint', WOOD, .005, turned(0, 0, q * 100))
    elif k == 2: R.box(c, (.50, .03, .06), 'plastic', (.46, .15, .05), .008, turned(4, 0, q * 90))
    else: R.cyl(c + V((-.25, q, 0)), c + V((.25, -q, 0)), .013, 'paint', WOOD, 10); R.lathe(c + V((.25, -q, 0)), X, [(.02, 0), (.045, .03), (.045, .06), (0, .08)], 'steel', n=12, sx=.4)
    [knob(c + V((s * .20, 0, 0)), .024, (.70, .60, .42) if s < 0 else (.50, .53, .58)) for s in (-1, 1)]
R.A['posts'].append([lx(.3), lz(.3), .24]); [stick((hx - .30 + i * .05, 1.7 + i * .02, lz(1.7) + .02), (.1, -1, 0)) for i in range(2)]; text(R, '위로 가려면 아래로', (2.62, 1.58, AZ - .035), (0, 0, -1), .075, (.92, .9, .8), 'paint', turn=3) if False else None
# --- the nest beside it: bed, table of a cupboard door, tins, strokes on the wall
with put(R, at(3.05, 0, 6.55, 8)):
    R.box((-.35, .06, 0), (1.95, .11, .72), 'cloth', (.42, .40, .34), .045, seg=3) if False else R.box((-.05, .06, .05), (1.55, .11, .78), 'cloth', (.46, .43, .36), .045, seg=3); C.crease(R, -.80, .30, -.36, .46, .155, (.42, .13, .04), .05, 9, 0, n=36, m=26); C.pillow(R, .50, .11, .06, .34, .52, .11, 0, (.72, .70, .62)); book((-.05, .175, .15), 30, (.05, .12, .22), True)
R.block(2.2, AX - .5, 6.05, 7.3) if False else R.block(2.2, AX, 6.08, 7.25)
with put(R, at(1.05, 0, 6.75, -14)):
    [crate(R, (s * .30, 0, 0), (.36, .34, .40), (.20, .24, .15)) for s in (-1, 1)]; R.box((0, .355, 0), (1.0, .022, .56), 'paint', BONE, .005); R.box((.3, .37, .2), (.02, .02, .10), 'steel', r=.005); pot((-.25, .367, -.05), .11, .10, 40); tin((.10, .367, .12), open_=True); tin((.28, .367, -.12)); fork((.02, .368, -.14), 30, 1); C.mug(R, .36, .367, .08, (.7, .68, .6), False); R.lathe((-.02, .367, .16), Y, [(.03, 0), (.03, .05), (.004, .052), (.003, .07)], 'plastic', (.85, .80, .66), 14); R.box((-.38, .372, .15), (.16, .006, .11), 'cloth', KRAFT, 0)
R.block(.5, 1.62, 6.4, 7.12); spot(R, 0, (1.75, 0, 6.05), '생존자의 자리: 깡통과 날짜를 새긴 벽 옆 상자', (1.05, .4, 6.75))
for w in range(9):          # strokes in fives
    x, y = 3.95 - (w % 5) * .27, 1.62 - (w // 5) * .22
    for k in range(5 if w < 8 else 3): R.box((x - k * .034, y, AZ - .030) if k < 4 else (x - .05, y, AZ - .032), (.007, .13, .003) if k < 4 else (.007, .19, .003), 'paint', (1.0, .97, .88), 0, turned(0, 0, g.uniform(-4, 4)) if k < 4 else turned(0, 0, 62))
text(R, '천장이 바닥', (3.1, 1.86, AZ - .03), (0, 0, -1), .07, (1.0, .97, .88), 'paint', turn=2); [tin((3.75 + g.uniform(-.2, .15), 0, 5.75 + g.uniform(-.15, .15)), k % 3 == 0, open_=k % 3 != 0, yaw=g.uniform(0, 360)) for k in range(0)]
[tin((1.95 + (k % 4) * .095, .0 + (k // 4) * .11, 7.38), open_=False, tint=((.55, .06, .03), (.08, .22, .30), (.60, .42, .08))[k % 3]) for k in range(7)]
# --- spilled: under the galley its cupboards' insides, trays, mugs, pots
random.seed(3); SP = []
def free(x, z, r=.16): 
    if any(math.hypot(x - a, z - b) < r for a, b in SP): return False
    SP.append((x, z)); return True
def scatter(cx, cz, rx, rz, n, r=.14):
    out_ = []
    while len(out_) < n: x, z = cx + g.gauss(0, rx), cz + g.gauss(0, rz); n -= .02; -AX + .35 < x < AX - .2 and .5 < z < AZ - .3 and not (2.1 < x and z > 5.95) and free(x, z, r) and out_.append((x, z))
    return out_
GW = AX - .8          # the galley is over this side of the world
for i, (x, z) in enumerate(scatter(GW - .2, 4.3, .50, 1.0, 46)):
    k = i % 9
    if k in (0, 1): plate((x, .012, z), g.uniform(.09, .12))
    elif k == 2: pot((x, .012 if i % 2 else .13, z), g.uniform(.09, .14), g.uniform(.08, .16), g.uniform(0, 360), None if i % 2 else turned(g.uniform(0, 360), 90, 0)); 
    elif k in (3, 4): tin((x, .010, z), g.random() < .7, yaw=g.uniform(0, 360))
    elif k == 5: C.mug(R, x, .012, z, g.choice((RUST, SAGE, (.7, .68, .6))), False)
    elif k == 6: traylet((x, .016, z), g.uniform(0, 360))
    else: [shard((x + g.uniform(-.12, .12), .014, z + g.uniform(-.12, .12))) for _ in range(5)]
for _ in range(34): x, z = GW - .5 + g.gauss(0, .8), 4.0 + g.gauss(0, 1.1); .3 < x < AX - .2 and .4 < z < 5.8 and fork((x, .010, z), g.uniform(0, 360), g.randrange(3))
R.block(AX - .72, AX, 3.3, 5.7) if False else None; spot(R, 1, (2.1, 0, 3.7), '쏟아진 주방 서랍 더미', (3.1, .1, 4.2))
for i, (x, z) in enumerate(scatter(-1.6, 2.6, 1.0, 1.2, 26, .2)):
    k = i % 8
    if k == 0: traylet((x, .016, z), g.uniform(0, 360), None, g.choice(((.62, .30, .10), (.16, .25, .30))))
    elif k == 1: C.mug(R, x, .012, z, RUST, False)
    elif k == 2: book((x, .010, z), g.uniform(0, 360), g.choice(((.35, .05, .03), (.05, .14, .24), (.10, .20, .10))), i > 8)
    elif k == 3: plate((x, .012, z))
    elif k == 4: boot((x, .010, z), g.uniform(0, 360), i < 12)
    elif k == 5: [R.box((x + g.uniform(-.2, .2), .012 + j * .0006, z + g.uniform(-.2, .2)), (.062, .0008, .09), 'plastic', (.95, .94, .9) if j % 3 else (.5, .05, .04), 0, turned(g.uniform(0, 360))) for j in range(9)]
    elif k == 6: C.paper(R, x, .010, z, g.uniform(0, 360), 2)
    else: tin((x, .010, z), True, yaw=g.uniform(0, 360))
with put(R, at(-2.75, .0, 5.7, 25)):                      # a cupboard that came down whole
    M0 = R.M; R.M = M0 @ Matrix.Translation((0, .23, 0)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(4), 4, 'Y'); R.box((0, 0, 0), (.72, 1.45, .42), 'paint', NAVE, .010); R.box((-.18, 0, -.215), (.34, 1.36, .02), 'paint', SAGE, .006); R.box((-.06, .1, -.232), (.02, .16, .02), 'steel', r=.005); R.box((.18, 0, -.212), (.34, 1.36, .006), 'rubber', BLACK, 0); [R.box((.18, -.4 + i * .4, -.216), (.34, .02, .01), 'steel', r=0) for i in range(3)]; R.M = M0
R.block(-3.35, -2.1, 4.95, 6.45)
with put(R, at(-2.0, 0, 6.6, 70)): sheet(R, [(-.55, .02, -.4), (.6, .02, -.35), (.55, .02, .4), (-.6, .02, .42)], 'cloth', (.30, .34, .40), 6, .035, 26, 18)
# a chair that was loose; it lies on its back
with put(R, Matrix.Translation((-.55, .335, 4.35)) @ Matrix.Rotation(math.radians(-35), 4, 'Y') @ Matrix.Rotation(math.radians(-94), 4, 'X') @ Matrix.Translation((0, -.45, 0))): np_ = len(A['posts']); C.chair(R, 0, 0, 0, (.40, .13, .045), high=False, arms=False, swivel=False); del A['posts'][np_:]
R.block(-.95, -.15, 3.95, 4.75)
R.lathe((-3.05, .05, .75), (.3, 1, .1), [(.14, 0), (.155, .012), (.155, .05), (.14, .06), (.135, .045), (0, .045)], 'plastic', RUST, 30, caps=(True, False)); R.lathe(V((-3.05, .05, .75)) + V((.3, 1, .1)).normalized() * .046, (.3, 1, .1), [(.134, 0), (0, .001)], 'plastic', (.9, .88, .8), 30, caps=(False, False)); C.line(R, [V((-3.05, .05, .75)) + V((.3, 1, .1)).normalized() * .049 + V(q) for q in ((0, 0, 0), (.07, -.021, .0))], (.3, 1, .1), .010, 'plastic', DARK)          # the clock of the mess
# ================================================================ II. the break: rock between the two halves
B0, B1, CY, CH = AZ, 10.7, .5, 2.6; N_ = 46; Mz = 22
def rk(x, y, z, a=.34): return noise.noise((x * .9 + 3, y * .9, z * .9)) * a + noise.noise((x * 2.6, y * 2.6 + 9, z * 2.6)) * a * .36 + noise.noise((x * 7, y * 7, z * 7 + 5)) * a * .12
L = []
for j in range(Mz + 1):
    t = j / Mz; z = B0 + .03 + (B1 - B0 - .06) * t; w = 3.05 - .55 * math.sin(t * pi) + (.0 if t < .5 else -.35 * (t - .5) * 2); h = 2.75 + .30 * math.sin(t * pi * .9); y0 = CY * min(1, max(0, t)); r = []
    for i in range(N_):
        a = 2 * pi * i / N_; x = math.cos(a); y = math.sin(a); X_ = w * math.copysign(abs(x) ** .55, x)
        if y < -.05: p = V((X_, y0 - .012 + .03 * abs(noise.noise((X_ * 2, 0, z * 2))) - .02, z)); e = abs(X_) / w; p.y += max(0, e - .72) * 1.1 + max(0, e - .72) * 2 * rk(X_, 0, z)          # the floor, heaped at its sides
        else: p = V((X_, y0 + .10 + (h - y0) * max(0, y) ** .62, z)); k = min(1, (p.y - y0) / .5); n = V((-x, -y, 0)); p += n * (rk(p.x, p.y, z, .55) * k + .06 * k) * min(1, 6 * t, 6 * (1 - t)) + V((0, 0, 0))
        r.append(p)
    L.append(r)
vs = [p for r in L for p in r]; fs = [[j * N_ + i, j * N_ + (i + 1) % N_, (j + 1) * N_ + (i + 1) % N_, (j + 1) * N_ + i] for j in range(Mz) for i in range(N_)]; c0 = V((0, 1.5, (B0 + B1) / 2)); f = fs[N_ // 4 + 3 * N_]; nn = (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]]); fs = fs if nn.dot(c0 - vs[f[0]]) > 0 else [q[::-1] for q in fs]; R.add(vs, fs, 'stone', (1.15, 1.0, .86))
A['floors'].append([-1.75, 1.75, B0 - .1, B1 + .1, 0, CY])
def stone(p, r, tint=(1.15, 1.0, .86), seed=0):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2 if r > .12 else 1, radius=1)
    for v in b.verts: v.co = V(p) + V((v.co.x, v.co.y * .72, v.co.z)) * r * (1 + .55 * noise.noise(v.co * 1.3 + V((seed * 3.1, seed, 0))))
    R.bm(b, 'stone', tuple(q * g.uniform(.8, 1.1) for q in tint))
fy = lambda z: CY * min(1, max(0, (z - B0) / (B1 - B0)))
for i in range(90): z = g.uniform(B0 - .5, B1 + .7); x = g.choice((-1, 1)) * (g.uniform(1.4, 2.2) if B0 < z < B1 else g.uniform(.2, 2.2)); r = g.uniform(.015, .07) if i > 16 else g.uniform(.09, .24); (r < .05 or abs(x) > 1.7 and B0 + .1 < z < B1 - .1) and stone((x, fy(z) + r * .3, z), r, seed=i)
# torn plates, frames and wires round both ends
def ragged(z, s, x0, x1, y0, y1, tint, seed):
    q = random.Random(seed)
    def torn(a, b, d, deep, curl, sh):                       # the plating along one side of the hole: an edge like torn paper, bent out of the plane; a to b on the edge, d into the hole
        a, b, d = V(a), V(b), V(d); u = b - a; l = u.length; m = max(4, int(l / .055)); D = []; ph = q.uniform(0, 9); v = 0.
        for i in range(m + 1): t = i / m * l; v = v * .55 + q.uniform(-.5, .5) * .05; D.append(max(.015, deep * (.45 + .75 * abs(noise.noise((t * 1.1 + ph, sh, 0))) * 2 + .22 * noise.noise((t * 4.2 + ph, sh, 3))) + v))
        c = [curl * (.35 + 1.1 * noise.noise((i / m * l * .8 + ph, sh, 7)) + .3) for i in range(m + 1)]; k = 4; P = [[a + u * i / m + d * (D[i] * j / k * 1.0 - .05) + Z * s * (.012 + c[i] * D[i] * (j / k) ** 2) for j in range(k + 1)] for i in range(m + 1)]; F_ = [[i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j] for i in range(m) for j in range(k)]; vs = [p for r in P for p in r]
        R.add(vs, F_, 'steel', tint); R.add([p + Z * .004 for p in vs], [f[::-1] for f in F_], 'steel', tuple(e * .7 for e in tint))
    for sh in (0, 1): torn((x0 - .02, y1 + .02, z + s * .012 * sh), (x1 + .02, y1 + .02, z + s * .012 * sh), (0, -1, 0), (.34, .20)[sh], (.5, 1.5)[sh], sh + seed * 5); torn((x0 - .02, y0, z + s * .012 * sh), (x0 - .02, y1, z + s * .012 * sh), (1, 0, 0), (.30, .18)[sh], (.5, 1.4)[sh], sh + 2 + seed * 5); torn((x1 + .02, y0, z + s * .012 * sh), (x1 + .02, y1, z + s * .012 * sh), (-1, 0, 0), (.30, .18)[sh], (.5, 1.4)[sh], sh + 4 + seed * 5)
    for i in range(11): x = q.uniform(x0 + .1, x1 - .1); l = q.uniform(.3, 1.15); a = V((x, y1 + .02, z + s * .05)); R.pipe([a, a + V((q.uniform(-.1, .1), -l * .5, q.uniform(0, .15) * s)), a + V((q.uniform(-.25, .25), -l, q.uniform(0, .35) * s))], q.uniform(.0045, .010), 'rubber', q.choice((WHITE, (8, 2.4, .5), (.8, 2.8, 6), (2, 2, 2), (6, .6, .4))), 7, bend=.12); 
    for i in range(5): x = q.uniform(x0, x1); R.box((x, y1 - .02, z + s * q.uniform(.03, .10)), (q.uniform(.25, .6), q.uniform(.10, .30), .07), 'cloth', (.70, .52, .16), .03, turned(q.uniform(-20, 20), 0, q.uniform(-30, 30)))          # insulation
    for i in range(3): x = x0 + (x1 - x0) * (.2 + .3 * i); R.pipe([(x, y1 + .25, z + s * .06), (x, y1 - .15, z + s * .10), (x + q.uniform(-.1, .1), y1 - .3, z + s * .3)], .028, 'steel', (.5, .5, .48), 12, bend=.12)
for z, f, w, y0, y1 in ((B0 + .012, 1, 2.3, -.1, AH - .35), (B1 - .012, -1, 1.9, 0, CY + CH - .35)):          # the backs of the two bulkheads
    a, b = ((-3.6, z), (3.6, z)) if f > 0 else ((3.6, z), (-3.6, z)); R.wall(a, b, 0, 3.5, 'paint', (.13, .13, .12), [(3.6 - w, 3.6 + w, y0, y1)])
    for x in (-3.1, -2.6, 2.6, 3.1): R.box((x, 1.7, z + f * .05), (.07, 3.4, .10), 'paint', (.17, .17, .16), .004)
ragged(B0 + .01, 1, -2.3, 2.3, 0, AH - .35, (.55, .54, .50), 1); ragged(B1 - .01, -1, -1.9, 1.9, CY, CY + 2.25, (.55, .54, .50), 2)
for a, b, q in (((-2.55, .0, 8.35), (-1.35, 2.75, 8.75), 5), ((2.45, .0, 9.1), (2.05, 2.8, 8.6), -8)): a, b = V(a), V(b); u = (b - a).normalized(); R.box((a + b) / 2, (.12, (b - a).length, .16), 'paint', NAVE, .006, Matrix((u.cross(Z).normalized(), u, u.cross(Z).normalized().cross(u))).transposed()); 
R.block(-2.9, -1.75, B0, B1) if False else None
R.pipe([(-1.55, 1.05, 7.4), (-1.5, .98, 8.4), (-1.55, 1.2, 9.4), (-1.4, 1.42, 10.9)], .010, 'cloth', (.70, .60, .42), 8, bend=.3); [stick((-1.52 + .02 * i, y - .02, z), (.15, -1, .1), i != 2) for i, (y, z) in enumerate(((1.02, 7.9), (.99, 8.7), (1.15, 9.3), (1.33, 10.1)))]          # a hand line with light sticks
for y, z in ((1.02, 7.62), (1.2, 9.4), (1.42, 10.75)): knob((-1.52, y, z), .03)
stick((.9, .16, 8.7), (1, .02, .4)); stick((1.25, .36, 9.8), (-.5, .02, 1)); spot(R, 2, (1.35, .25, 9.2), '바위 틈에 끼운 가방', (1.95, .5, 9.2))
with put(R, at(1.95, fy(9.2) + .12, 9.2, 64, 0, 12)): crate(R, (0, 0, 0), (.52, .30, .34), (.42, .13, .04))
# ================================================================ III. the bridge, overhead
CX_, C0, C1, CH = 4.0, B1, 18.3, 2.6
with over(R, CH, CY):
    R.deck(-CX_, CX_, C0, C1, 0, 'rubber', tint=(3.0, 3.2, 3.6)); chamber(R, -CX_, CX_, C0, C1, CH, [(.12, .9, NAVE, 'paint'), (1.0, 2.0, (.52, .55, .55), 'paint'), (2.0, CH, (.52, .55, .55), 'paint')], dict(near=[(0, 3.8, .35, CH)], far=[(0, 6.0, .95, 2.05)], left=[(13.4, 1.0, 0, 2.1)]), w=1.1, ceil=None, seed=13, gone=.05, slack=.05, rail=(.95, .09, RUST), skirt=(.55, .55, .55))
    for z in (13.0, 15.6): [rib(R, s * (CX_ - .02), z + (.0 if s > 0 or z > 14 else -.6), (-s, 0, 0), CH, (.30, .32, .34), .2, .14) for s in (-1, 1)]
    # helm: a long console with three chairs before it
    with put(R, at(0, 0, 16.75, 180)):
        for x in (-2.0, 0, 2.0):
            R.loft([[(x - .95, y, z) for y, z in ((0, -.30), (0, .30), (.70, .42), (.80, .36), (1.02, -.08), (1.02, -.30))], [(x + .95, y, z) for y, z in ((0, -.30), (0, .30), (.70, .42), (.80, .36), (1.02, -.08), (1.02, -.30))]], 'paint', (.34, .36, .37)); n = V((0, .895, .447)); up = V((0, .447, -.895)); T_ = rotto_(n, up) if False else C.rotto(n, up); P = lambda a, b, k=.004: V((x + a, .91, .14)) + up * b + n * k
            on = x == 2.0; R.box(P(0, .05), (.66, .26, .02), 'plastic', DARK, .006, T_); R.box(P(0, .05, .015), (.60, .21, .004), 'glow' if on else 'plastic', WHITE if on else (.012, .02, .022), 0, T_)
            for i in range(9): R.box(P(-.80 + i * .05 + (1.2 if i > 4 else 0) - (.0), -.02 + .07 * (i % 3), .008), (.034, .034, .014), 'plastic', g.choice((BONE, RUST, DARK, YEL)), .003, T_)
            [R.lathe(P(-.40 + i * .2, -.16, 0), n, [(.026, 0), (.026, .004), (.018, .006), (.016, .026), (0, .028)], 'plastic', DARK, 14) for i in range(5)]; R.box((x, .36, .372), (1.5, .5, .012), 'paint', NAVE, .004, turned(0, 9.8))
        R.pipe([(-.16, 1.02, -.18), (-.16, 1.16, -.14), (.16, 1.16, -.14), (.16, 1.02, -.18)], .014, 'steel', n=9, bend=.05)
    for x, y in ((-2.0, 165), (0, 200), (2.0, 176)): C.chair(R, x, 15.65, 0 + (y - 180), (.09, .11, .14), 'plastic')
    # belts that hang down from the seat, a jacket caught by its collar
    # captain's chair on its step
    R.box((0, .09, 13.35), (1.7, .18, 1.5), 'paint', NAVE, .012); hazard(R, (.85, 14.105), (-.85, 14.105), .09, (0, 0, 1)); C.chair(R, 0, 13.3, 0, (.40, .13, .045), y=.18); [R.box((s * .52, .62, 13.4), (.16, .86, .5), 'paint', (.34, .36, .37), .012) for s in (-1, 1)]; [R.box((s * .52, 1.06, 13.45), (.13, .012, .34), 'glow' if s > 0 else 'plastic', WHITE if s > 0 else (.02, .03, .03), 0) for s in (-1, 1)]
    # the side: racks with their doors
    for i, z in enumerate((11.9, 12.55, 14.6, 15.25)): C.rack(R, CX_ - .34, z, -90, 2.0, .62, .60, 50 + i, (.10, .12, .14))
    for z in (11.6, 14.55, 16.0): 
        with put(R, at(-CX_ + .34, 0, z, 90)): R.box((0, .46, 0), (1.1, .92, .62), 'paint', (.34, .36, .37), .012); R.box((0, 1.40, -.20), (1.0, .72, .16), 'paint', (.34, .36, .37), .012); R.box((0, 1.42, -.112), (.80, .46, .02), 'plastic', DARK, .006); R.box((0, 1.42, -.100), (.72, .38, .004), 'glow' if z == 14.55 else 'plastic', WHITE if z == 14.55 else (.012, .02, .022), 0); C.keyboard(R, 0, .92, .10, 0, DARK, .42); [R.box((0, .24 + i * .28, .316), (1.0, .25, .014), 'paint', NAVE, .004) for i in range(3)]
    gate(R, 13.4, -CX_ - .16, -CX_ + .02, 1.0, 2.1, NAVE, (False, True), 'z'); R.box((-CX_ - .10, 1.05, 13.4), (.05, 2.1, 1.02), 'paint', (.42, .43, .40), .006); R.lathe((-CX_ - .075, 1.1, 13.4), X, [(.05, 0), (.05, .04), (.02, .05), (.02, .09)], 'steel', n=16); R.pipe([(-CX_ + .01, 1.1 + math.sin(t) * .19, 13.4 + math.cos(t) * .19) for t in (i * pi / 12 for i in range(25))], .015, 'steel', (.8, .8, .78), 8, bend=.01, k=1); [R.cyl((-CX_ + .01, 1.1, 13.4), (-CX_ + .01, 1.1 + math.sin(t) * .19, 13.4 + math.cos(t) * .19), .011, 'steel', n=8) for t in (.5, 2.6, 4.7)]
    text(R, '함교', (-2.9, 1.55, C0 + .028), Z, .17, RUST, 'paint'); 
    # window frames
    for x in (-3.0, -1.0, 1.0, 3.0): R.box((x, 1.5, C1 + .03), (.12, 1.22, .22), 'paint', NAVE, .010)
    for y in (.93, 2.07): R.box((0, y, C1 + .03), (6.2, .12, .22), 'paint', NAVE, .010)
    for s in (-1, 1): R.box((s * 2.0, 1.5, C1 + .05), (1.9, 1.06, .012), 'mirror', (.05, .06, .07), 0)
    C.duct(R, (3.62, CH - .17, C0 + 1.0), (3.62, CH - .17, C1 - .1), .15, (.62, .62, .6))
R.block(-CX_, -CX_ + .55, C0 + .9, C1) 
ground(-CX_, CX_, C0, C1, CY, (.80, .82, .82), {(3, 2), (9, 4)}, {(3, 4), (9, 2), (6, 5)}); R.floor(-CX_, CX_, C0, C1, CY)
# the broken pane: rock looks in, and gravel has come through
wy = CY + CH - 1.5; r_ = [[V((-1.15 + 2.3 * i / 16, wy - .75 + 1.5 * j / 12, C1 + .30)) for i in range(17)] for j in range(13)]
for r in r_:
    for p in r: p.z += rk(p.x * 1.4, p.y * 1.4, 3, .5) - .02
R.add([p for r in r_ for p in r], [[j * 17 + i, (j + 1) * 17 + i, (j + 1) * 17 + i + 1, j * 17 + i + 1] for j in range(12) for i in range(16)], 'stone', (1.15, 1.0, .86))
for i in range(12): s = i / 12 * 2 * pi; c = V((math.cos(s) * .92, wy + math.sin(s) * .50, C1 + .05)); d = V((-math.cos(s) * g.uniform(.12, .42), -math.sin(s) * g.uniform(.10, .3), 0)); t = V((-math.sin(s), math.cos(s), 0)) * g.uniform(.10, .2); R.loft([[c - t, c + t, c + d], [c - t + Z * .008, c + t + Z * .008, c + d + Z * .008]], 'mirror', (.10, .12, .13))
m = 20; k = 7; hp = lambda x, z: max(0, 1 - (math.hypot(x / 1.35, (C1 - z) / 1.15)) ** 1.3) * .62
G_ = [[V((-1.5 + 3.0 * i / 24, 0, C1 - 1.3 + 1.32 * j / 14)) for i in range(25)] for j in range(15)]
for r in G_:
    for p in r: h = hp(p.x, p.z); p.y = CY + h + (rk(p.x * 2, 0, p.z * 2, .16) * min(1, h * 6) if h > 0 else -.02)
R.add([p for r in G_ for p in r], [[j * 25 + i, (j + 1) * 25 + i, (j + 1) * 25 + i + 1, j * 25 + i + 1] for j in range(14) for i in range(24)], 'stone', (1.15, 1.0, .86))
for i in range(70): x, z = g.gauss(0, .9), C1 - abs(g.gauss(0, .8)) - .05; r = g.uniform(.015, .055) if i > 9 else g.uniform(.07, .16); stone((x, CY + hp(x, z) + r * .3, z), r, seed=200 + i)
R.block(-1.45, 1.45, C1 - 1.15, C1)
# what lay on the bridge: charts, a mug, headsets, the recorder on its cable, a coat, a globe of the sky
for i in range(26): x, z = g.uniform(-3, 3), g.uniform(11.2, 17.0); C.paper(R, x, CY + .010, z, g.uniform(0, 360), 1, *((.21, .297) if i % 3 else (.42, .55)), tint=g.choice(((1.15, 1.13, 1.05), (.35, .48, .60), (1.0, .92, .72))))
for i in range(7): book((g.uniform(-2.8, 2.6), CY + .010, g.uniform(11.4, 16.6)), g.uniform(0, 360), g.choice(((.35, .05, .03), (.05, .14, .24), (.10, .20, .10), (.38, .30, .12))), i % 2 == 0)
C.headset(R, -.9, CY + .012, 15.2, 40); C.headset(R, 1.5, CY + .012, 14.3, 200); C.mug(R, .75, CY + .012, 12.3, (.05, .12, .25), False); boot((-2.2, CY + .012, 14.9), 60); boot((-1.9, CY + .012, 14.65), 130, True); helmet_at = Matrix.Translation((1.25, CY + .20, 15.6)) @ Matrix.Rotation(math.radians(50), 4, 'Y') @ Matrix.Rotation(math.radians(70), 4, 'Z') @ Matrix.Translation((0, -.2, 0))
with put(R, helmet_at): helmet(R)
R.block(1.0, 1.5, 15.35, 15.85)
with put(R, at(.05, CY, 13.4, 20)):                       # the ship's recorder, fallen from under the captain's step; its cable still goes up
    R.box((0, .13, 0), (.46, .24, .30), 'paint', (.75, .22, .03), .03, seg=3); [R.box((s * .16, .13, 0), (.03, .25, .31), 'paint', (.9, .88, .8), .004) for s in (-1, 1)]; R.lathe((.0, .13, .15), Z, [(.05, 0), (.05, .012), (.03, .016)], 'steel', n=18); R.box((-.02, .254, .02), (.16, .003, .08), 'plastic', (.9, .88, .8), 0); text(R, '기록 장치', (-.02, .256, .02), Y, .022, DARK, up=-Z)
R.pipe([(.22, CY + .14, 13.32), (.55, CY + .05, 13.1), (.62, CY + .5, 13.0), (.45, CY + 1.6, 13.1), (.55, CY + 2.45, 13.2)], .011, 'rubber', (8, 2.4, .5), 8, bend=.25); R.block(-.25, .35, 13.15, 13.65); spot(R, 3, (-.55, CY, 13.4), '함장석 아래로 떨어진 항해 기록 장치', (.05, CY + .15, 13.4))
sheet(R, [(-.34, CY + 1.90, 13.0), (.02, CY + 1.95, 13.02), (.06, CY + 1.05, 13.10), (-.42, CY + 1.0, 13.05)], 'cloth', (.05, .07, .15), 9, .05, 20, 26)          # his coat hangs from the chair, collar up
[R.box((x + s * .17, CY + CH - .92, 15.68), (.045, .72, .004), 'cloth', (.16, .15, .13), 0, turned(0, g.uniform(-5, 5), s * 4)) for x in (-2.0, 0, 2.0) for s in (-1, 1)]; [R.box((x + s * .19, CY + CH - 1.30, 15.68), (.05, .06, .016), 'steel', r=.004) for x in (-2.0, 0, 2.0) for s in (-1, 1)]
with put(R, at(2.9, CY, 17.3, -30)):                       # a locker that burst
    R.box((0, .22, 0), (1.5, .42, .5), 'paint', NAVE, .012); R.box((-.38, .30, -.38), (.70, .02, .42), 'paint', SAGE, .005, turned(0, 38)); R.box((.38, .438, 0), (.70, .02, .46), 'paint', SAGE, .005, turned(0, 0, 3)); [folded(R, (-.6 + i * .24, 0, -.5), 10 * i, g.choice(((.16, .20, .28), (.62, .60, .52), (.42, .13, .04)))) for i in range(3)]
R.block(2.1, CX_, 16.75, 17.9); spot(R, 4, (1.95, CY, 16.4), '터진 사물함: 제복과 꾸러미', (2.7, CY + .3, 17.1)); R.lathe((-2.7, CY + .11, 16.9), (.4, 1, .2), [(0, -.12)] + [(.12 * math.sin(i * pi / 12), -.12 * math.cos(i * pi / 12)) for i in range(1, 12)] + [(0, .12)], 'plastic', (.04, .10, .16), 24, caps=(False, False)); R.pipe([V((-2.7, CY + .13, 16.9)) + V((math.cos(t) * .15, math.sin(t) * .05, math.sin(t) * .15)) for t in (i * pi / 14 for i in range(29))], .006, 'steel', BRASS, 7, bend=.01, k=1); A['posts'].append([-2.7, 16.9, .16])
text(R, '아래를 봐', (-3.1, CY + 1.62, C0 + .03), Z, .09, (1.0, .97, .88), 'paint', turn=-4)
for a, b, n in (((-AX + .05, 2.5, .4), (-AX + .05, 2.5, 7.2), X), ((CX_ - .05, CY + 2.35, 16.0), (CX_ - .05, CY + 2.35, 18.0), -X), ((-CX_ + .05, CY + 2.35, 16.7), (-CX_ + .05, CY + 2.35, 18.1), X)): R.lamp(a, b, n, .016, 'red', False, on=False)
A['wish'] = ['식당', '함교', '천장이 바닥']
close(R, 'ruin_e', [(-3.8, 3.7, .4, 5.8, 0, 26), (-3.6, 2, 5.8, 7.3, 0, 12), (-1.5, 1.5, 7.7, 10.6, .25, 14), (-3.3, 3.2, 11.0, 17.0, .5, 34), (HAT[0] - .3, HAT[0] + .3, HAT[1] - .3, HAT[1] + .3, 1.2, 4)],
      [[[-.4, 1.62, .5], [.5, 1.25, 7]], [[-3.0, 1.62, 1.0], [2.2, 1.0, 5.6]], [[-.6, 1.6, 5.3], [3.2, 1.25, 6.0]], [[-.4, 1.62, 6.6], [.2, 1.5, 11]], [[-2.4, 2.1, 11.3], [1.5, 1.7, 16.5]], [[2.6, 2.1, 12.2], [-2.0, 1.4, 17.5]], [[.6, 2.1, 12.2], [-.2, 1.1, 18]], [[1.0, 2.0, 10.9], [-.6, 1.3, 7]]])
