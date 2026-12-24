"""Distortion field room, deck 1: a black ball that nothing holds, in three rings, over a round well. White room, so that the ball is the darkest thing aboard.   See room_run.sh"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_drive_parts import *
R = Room(41); X0, X1, Z1, H = -8.5, 8.5, 17.2, 4.5; PALE, CLEAN, TEAL, SOOT = (.50, .54, .55), (.86, .88, .88), (.02, .26, .27), (.07, .075, .08); C = V((0, 2.12, 8.6)); WELL = 2.75
shell(R, X0, X1, Z1, H, 1.4, 2.2, PALE, CLEAN, TEAL, frames=(-5.2, 5.2), fc=(.42, .46, .47), pits=[(-3.2, 3.2, 5.4, 11.8, 1.3)], leaf=CLEAN, floor='stone', ftint=(1.5, 1.5, 1.5), ceil=(1.25, 1.3, 1.3))
# the round well: square pit closed to a circle by a plate
n = 72
for i in range(n):
    t0, t1 = i * 2 * pi / n, (i + 1) * 2 * pi / n
    def sq(t): c, s = math.cos(t), math.sin(t); k = 3.2 / max(abs(c), abs(s)); return V((c * k, .002, 8.6 + s * k))
    def cr(t, r=WELL, y=.002): return V((math.cos(t) * r, y, 8.6 + math.sin(t) * r))
    R.quad(cr(t0), cr(t1), sq(t1), sq(t0), 'steel', (.62, .64, .66)); R.quad(cr(t0), cr(t0, WELL, -1.3), cr(t1, WELL, -1.3), cr(t1), 'paint', (.30, .33, .34))
O = V((0, 0, 8.6)); UP = (0, 1, 0); ring(R, O, UP, rr(WELL - .10, WELL + .12, -.06, .035, .012), 'steel', n=96); bolts(R, O + V((0, .035, 0)), UP, WELL + .01, 48, .013, .012); ring(R, O, UP, rr(WELL + .22, WELL + .34, .003, .005, .0008), 'paint', TEAL, n=96); ring(R, O, UP, rr(WELL - .13, WELL - .11, -.20, -.16, .004), 'glow', n=96)
for r in (2.3, 1.75, 1.2, .65): ring(R, O + V((0, -1.18, 0)), UP, rr(r - .10, r, -.12, .02 + .05 * (2.3 - r), .015), 'steel', COPPER if r in (1.75, .65) else (.7, .74, .76), n=80); bolts(R, O + V((0, -1.16 + .05 * (2.3 - r), 0)), UP, r - .05, int(r * 14), .010, .010)
for i in range(12): t = i * pi / 6; d = V((math.cos(t), 0, math.sin(t))); R.box(O + d * 1.6 + V((0, -1.24, 0)), (1.9, .10, .07), 'paint', SOOT, .006, frame(d))
# ---- the ball
R.piece = 'Orb'; R.A['pieces']['Orb'] = list(C); R.lathe(C, UP, [(max(0, math.sin(k * pi / 40)) * .82, -math.cos(k * pi / 40) * .82) for k in range(41)], 'ceramic', (.004, .004, .006), 72, caps=(False, False)); R.piece = ''
def gimbal(name, r, ax, a, b, tint):
    R.piece = name; R.A['pieces'][name] = list(C); q, u, w = rotm(ax); ring(R, C, ax, rr(r, r + a, -b, b, .018), 'paint', tint, n=112); ring(R, C, ax, rr(r + a * .3, r + a * .7, -b - .012, b + .012, .004), 'steel', n=112); ring(R, C, ax, rr(r - .006, r + .01, -.02, .02, .003), 'steel', COPPER, n=112)
    for s in (-1, 1): bolts(R, C + V(q) * s * b, V(q) * s, r + a * .16, 36, .008, .008); bolts(R, C + V(q) * s * b, V(q) * s, r + a * .85, 36, .008, .008)
    for i in range(12):
        t = i * pi / 6 + .26; d = u * math.cos(t) + w * math.sin(t); R.lathe(C + d * (r + .002), -d, [(.05, -.03), (.05, .01), (.032, .035), (.012, .085), (.004, .10)], 'steel', (.9, .92, .95), 16); R.box(C + d * (r + a + .012), (.03, .10, .10), 'plastic', SOOT, .006, frame(d, q)); R.box(C + d * (r + a + .028), (.004, .05, .012), 'glow', r=0, rot=frame(d, q))
    R.piece = ''
gimbal('RingA', 1.12, (.94, .28, .20), .12, .075, CLEAN); gimbal('RingB', 1.40, (-.25, .80, .55), .13, .085, (.02, .30, .31)); gimbal('RingC', 1.70, (.05, .30, .95), .15, .10, CLEAN)
R.A['moves'] = [dict(piece='Orb', about=list(C), how='bobs 3 cm; shrinks and trembles when the field is damaged; absorbs light'), dict(piece='RingA', about=list(C), axis=[.94, .28, .2], how='turns, 0.7 rad/s'), dict(piece='RingB', about=list(C), axis=[1, 0, 0], how='tilts, -0.45 rad/s'), dict(piece='RingC', about=list(C), axis=[0, 1, 0], how='turns, 0.25 rad/s')]
# ---- six arms that hold the field, not the ball
for i in range(6):
    t = i * pi / 3 + pi / 6; d = V((math.cos(t), 0, math.sin(t))); s = V((-d.z, 0, d.x)); foot = O + d * 3.75; at = lambda r, y, k=0.: O + d * r + V((0, y, 0)) + s * k
    R.box(foot + V((0, .05, 0)), (1.0, .10, .74), 'paint', SOOT, .012, frame(d)); [R.lathe(at(3.75 + a * .40, .10, b * .28), UP, [(.028, 0), (.028, .024), (.015, .026), (.015, .06)], 'steel', n=6) for a in (-1, 1) for b in (-1, 1)]
    P = [(3.95, .10, .30, .26), (3.98, .9, .22, .20), (3.88, 1.7, .17, .16), (3.6, 2.4, .13, .13), (3.15, 2.85, .10, .11), (2.75, 2.98, .08, .09)]; L = []
    for j, (r, y, a, b) in enumerate(P):
        q0, q1 = P[max(0, j - 1)], P[min(len(P) - 1, j + 1)]; tn = V((q1[0] - q0[0], q1[1] - q0[1], 0)).normalized(); nx, ny = -tn.y, tn.x; e = .3; L.append([at(r + nx * a * x, y + ny * a * x, b * z) for x, z in ((-1, -1 + e), (-1 + e, -1), (1 - e, -1), (1, -1 + e), (1, 1 - e), (1 - e, 1), (-1 + e, 1), (-1, 1 - e))])
    solid(R, L, 'paint', CLEAN)
    for sd in (-1, 1): line(R, [at(4.02, .10, sd * .30), at(4.06, .95, sd * .245), at(3.95, 1.75, sd * .20), at(3.65, 2.46, sd * .165)], .022, 'steel', COPPER if sd > 0 else (.8, .82, .85), .3, fl=False, n=10)
    a = at(2.80, 2.97); b = (C + d * 1.95 + V((0, .45, 0)) - a).normalized(); R.lathe(a, b, [(.12, -.06), (.13, 0), (.13, .16), (.10, .18), (.10, .22), (.15, .235), (.15, .25), (.10, .265), (.10, .29), (.15, .305), (.15, .32), (.09, .34), (.075, .50), (.03, .62), (.008, .70)], 'steel', (.85, .88, .92), 28); ring(R, a + b * .08, b, rr(.128, .145, -.04, .04, .004), 'paint', TEAL, n=28); ring(R, a + b * .43, b, rr(.08, .092, -.008, .008, .002), 'glow', n=24)
    R.box(at(4.17, .55), (.05, .40, .26), 'paint', TEAL, .006, frame(d)); panel_screws(R, at(4.196, .55), .26, .40, tuple(d), .03); gauge(R, at(4.21, .60), tuple(d), .05, .3 + i * .08); cables(R, [at(4.22, .10, .10), at(4.55, .03, .12), at(4.95, .02, .25), at(5.4, .02, .4)], 4, .013) if i in (0, 2, 3, 5) else None; R.A['posts'].append([foot.x, foot.z, .5])
A_ = [2 * pi * i / 36 for i in range(37)]                                                  # rail round the well with a gap at the door
P = [(math.cos(t) * 3.05, 0, 8.6 + math.sin(t) * 3.05) for t in [math.radians(-68 + i * 316 / 26) for i in range(27)]]; rail(R, P, tint=(.80, .82, .82), gap=.9, toe=False); R.pipe([(P[0][0], .92, P[0][2]), (.55, .76, 5.62), (0, .72, 5.55), (-.55, .76, 5.62), (P[-1][0], .92, P[-1][2])], .012, 'plastic', TEAL, n=8, bend=.3); R.A['posts'].append([0, 8.6, 3.1])
# ---- ceiling crown over the ball
ring(R, (0, H - .02, 8.6), (0, -1, 0), [(1.1, 0), (1.9, 0), (1.9, .10), (1.75, .22), (1.25, .22), (1.1, .10)], 'paint', (.42, .46, .47), n=80); bolts(R, (0, H - .24, 8.6), (0, -1, 0), 1.5, 24, .02, .02); R.lathe((0, H, 8.6), (0, -1, 0), [(.42, 0), (.42, .12), (.30, .18), (.26, .34), (.12, .44), (.05, .62), (.01, .80)], 'steel', (.85, .88, .92), 48); ring(R, (0, H - .26, 8.6), (0, -1, 0), rr(.29, .32, -.015, .015, .003), 'glow', n=48)
for i in range(6): t = i * pi / 3; d = V((math.cos(t), 0, math.sin(t))); R.pipe([V((0, H - .10, 8.6)) + d * .40, V((0, H - .10, 8.6)) + d * 1.12], .035, 'steel', COPPER, n=14)
# ---- posts of work: desk by the door, meters, a wall of tuned plates
at, m = desk(R, (-2.6, 0, 3.0), (0, 0, -1), 2.2, (.50, .54, .55), 5, kind='eye'); R.block(-3.75, -1.45, 2.65, 3.35); stool(R, (-2.7, 0, 2.1), (.5, .5, .5)); R.A['posts'].append([-2.7, 2.1, .2]); mug(R, tuple(m(.92, .30)), (.9, .9, .86), .6); R.sign('note2', tuple(at(.80, .60, .272)), (0, 0, -1), turn=5)
for i in range(4): cabinet(R, (X1 - .04, 0, 4.4 + i * .92), (-1, 0, 0), .88, 2.05, .44, (.50, .54, .55), (2, 0, 1, 2)[i], 20 + i)
R.block(X1 - .5, X1, 3.9, 7.7)
for i in range(7):
    z = 10.6 + i * .62; R.box((X1 - .10, 1.75, z), (.05, 1.5, .5), 'steel', COPPER if i % 3 == 1 else (.8, .84, .86), .006); [R.box((X1 - .13, 1.12 + j * .16, z), (.02, .012, .40), 'steel', r=.002) for j in range(9)]; [R.cyl((X1 - .12, y, z), (X1 - .145, y, z), .016, 'steel', n=6) for y in (1.05, 2.45)]; R.lathe((X1 - .10, 2.52, z), UP, [(.03, 0), (.05, .015), (.03, .03), (.05, .045), (.03, .06), (.02, .12)], 'ceramic', (.42, .16, .07), 16); R.pipe([(X1 - .10, 2.62, z), (X1 - .10, 3.0 + (i % 2) * .1, z), (X1 - .10, 3.0 + (i % 2) * .1, 15.6)], .012, 'steel', COPPER, n=8, bend=.05)
R.box((X1 - .06, 1.75, 12.46), (.03, 1.9, 4.6), 'paint', SOOT, .008)
# tanks of heavy gas, chained, at the far wall
for i in range(6):
    x = -7.6 + i * .46; R.lathe((x, 0, 16.75), UP, [(.17, 0), (.19, .015), (.19, 1.45), (.16, 1.58), (.06, 1.66), (.05, 1.72)], 'paint', (TEAL, TEAL, CLEAN, TEAL, (.62, .42, .05), CLEAN)[i], 32); R.lathe((x, 1.72, 16.75), UP, [(.028, 0), (.028, .07), (.018, .09)], 'steel', BRASS, 14); wheel(R, (x, 1.83, 16.75), UP, .05, (.1, .1, .1)); R.box((x, 1.02, 16.555), (.16, .20, .006), 'cloth', (1.1, 1.08, 1), .002); R.A['posts'].append([x, 16.75, .22])
for y in (.55, 1.25): R.box((-6.45, y, 16.99), (2.9, .06, .04), 'steel', r=.004); [ring(R, (-7.8 + k * .055, y - .02 * math.sin(k * pi / 49) - .0, 16.535), (0, 1, 0) if k % 2 else (0, 0, 1), tube(.020, .0045, 5), 'steel', n=10) for k in range(50)]
R.screen((0, 2.35, Z1 - .09), (0, 0, -1), 2.0, 1.1, 'eye'); R.box((0, 2.35, Z1 - .05), (2.3, 1.36, .04), 'paint', SOOT, .01); cabinet(R, (2.6, 0, Z1 - .04), (0, 0, -1), 1.1, 1.95, .44, (.50, .54, .55), 0, 31); cabinet(R, (3.74, 0, Z1 - .04), (0, 0, -1), 1.1, 1.95, .44, (.50, .54, .55), 1, 32); R.block(2, 4.3, 16.7, Z1)
# cart with a spare point, left where the work stopped
cx, cz = -6.7, 5.2; [R.box((cx, y, cz), (.62, .03, 1.0), 'steel', r=.006) for y in (.24, .78)]; [R.cyl((cx + a * .28, .10, cz + b * .47), (cx + a * .28, .98 if b < 0 else .80, cz + b * .47), .014, 'steel', n=10) for a in (-1, 1) for b in (-1, 1)]; R.cyl((cx - .28, .98, cz - .47), (cx + .28, .98, cz - .47), .015, 'steel', n=12)
for a in (-1, 1):
    for b in (-1, 1): R.lathe((cx + a * .28 - .014, .055, cz + b * .47), (1, 0, 0), [(.045, 0), (.053, .004), (.053, .024), (.045, .028)], 'rubber', WHITE, 20)
R.lathe((cx - .02, .905, cz + .35), (0, 0, -1), [(.12, -.06), (.13, 0), (.13, .16), (.10, .18), (.10, .22), (.15, .235), (.15, .25), (.10, .265), (.075, .43), (.03, .55), (.008, .63)], 'steel', (.85, .88, .92), 28) if False else R.lathe((cx - .02, .905, cz + .35), (0, 0, -1), [(.10, -.02), (.11, 0), (.11, .20), (.08, .24), (.06, .42), (.03, .55), (.008, .63)], 'steel', (.85, .88, .92), 28); R.box((cx - .02, .80, cz + .25), (.24, .02, .10), 'rubber', WHITE, .004); wrench(R, (cx + .2, .796, cz - .15), 80, .26); clipboard(R, (cx, .256, cz), 95); toolbox(R, (cx, .256, cz - .0), 90, TEAL) if False else None; R.block(cx - .35, cx + .35, cz - .55, cz + .55); mug(R, (cx + .2, .796, cz + .3), (.6, .22, .06), 2)
overhead(R, X0 + .05, X1 - .05, .5, H - .52, H, (CLEAN, TEAL, (.42, .46, .47)), rs=(.07, .05, .035, .02)); overhead(R, 1.0, Z1 - .5, X0 + .35, H - .52, H, (CLEAN, TEAL), rs=(.06, .045, .025), axis='z')
for z in (7.4, 7.75): line(R, [(X0 + .16, 0, z), (X0 + .16, H - .5, z)], .045, 'paint', TEAL if z < 7.5 else CLEAN); valve(R, (X0 + .16, 1.2, z), UP, (1, 0, 0), .045, TEAL); [R.box((X0 + .09, y, z), (.14, .03, .13), 'steel', r=.004) for y in (.5, 2.3)]
extinguisher(R, (1.35, .55, .04), (0, 0, 1)); R.sign('stripes', (0, 2.42, .05), (0, 0, 1), w=1.5); R.sign('alarm', (-2.3, 2.3, .046), (0, 0, 1), w=.5); R.sign('id', (1.4, 1.65, .044), (0, 0, 1), w=.34)
for n_, x, z, w, t in (('spot2', -2.2, 1.4, 1.3, 30), ('spot1', 4.9, 4.3, 1.4, 80), ('spot2', -6.0, 12.6, 1.5, 190), ('spot2', 5.4, 14.4, 1.3, 20)): R.sign(n_, (x, 0, z), UP, (0, 0, -1), w, .0025, t)
beacon(R, (-3.4, H - .02, 2.2)); beacon(R, (3.4, H - .02, 15.2))
lights(R, [(x, z - 1.2, x, z + 1.2) for x in (-6.9, 6.9) for z in (3.6, 8.6, 13.6)] + [(x - 1.2, z, x + 1.2, z) for x in (-3.0, 3.0) for z in (2.6, 14.6)] + [(-1.2, 4.6, 1.2, 4.6), (-1.2, 12.6, 1.2, 12.6)], H, .20)
R.A['wish'] = ['왜곡장 발생실', '검은 구를 만지지 말 것', '난간 안으로 들어가지 말 것', '중가스', '장 세기']
R.A['views'] = [[[0, 1.7, .6], [0, 1.9, 8.6]], [[-6.0, 1.8, 3.4], [.4, 1.7, 9]], [[3.2, 1.7, 13.4], [-.4, 1.8, 7.8]], [[-4.2, 1.8, 3.6], [-7.0, .9, 5.5]], [[5.2, 1.7, 9.4], [8.5, 1.6, 12.6]], [[-3.2, 1.7, 13.2], [-7, 1.1, 16.9]]]
bake(R, 'warpfield', OUT, eyes_of(X0 + .6, X1 - .6, .5, 4.6, 16) + eyes_of(X0 + .6, X1 - .6, 12.8, 16.2, 12) + eyes_of(X0 + .6, -4.6, 4.6, 12.8, 8) + eyes_of(4.6, X1 - .6, 4.6, 12.8, 8, 7))
