// A fight is recorded, handed out when it is over, and hangs together: node tests/test_reel_net.mjs PORT [seconds] [file to keep]
import { writeFileSync } from 'fs';
const [port, secs = '35', keep] = process.argv.slice(2); let bad = 0; const ok = (c, t) => { console.log((c ? 'ok      ' : 'FAIL    ') + t); if (!c) bad++; };
const ws = new WebSocket(`ws://127.0.0.1:${port}/ws`); ws.binaryType = 'arraybuffer'; const got = [], bits = []; let me, last, note, cut = false, early = 0;
ws.onmessage = e => { if (typeof e.data !== 'string') { bits.push(Buffer.from(e.data)); return; } const m = JSON.parse(e.data); if (m.t === 'hello') me = m.i; if (m.t === 's') last = m; if (m.t === 'reel') note = m; if (m.t === 'reelcut') cut = true; };
const nap = t => new Promise(r => setTimeout(r, t)), until = async (f, t) => { for (let i = 0; i < t * 20 && !f(); i++) await nap(50); return !!f(); };
ws.onopen = () => { for (const m of ['delta', 'class 0', 'join Tester']) ws.send(m); };
ok(await until(() => last, 10), 'joined'); ws.send('xo 1'); ws.send('radar 1'); ws.send('free 1');
await nap(1000); ws.send('reel 1 0'); await nap(300); ok(bits.length === 0, 'nothing is handed out while the fight goes on');
await nap(secs * 1000); if (!note) { ws.send('reel cut'); await until(() => cut, 5); }
ok(!!note, `a recording is offered: ${note?.size} bytes`); if (!note) process.exit(1);
let buf = Buffer.alloc(0); const t0 = Date.now();
while (buf.length < note.size) { const n = bits.length; ws.send(`reel ${note.no} ${buf.length}`); if (!await until(() => bits.length > n, 5)) break; const b = bits.at(-1); if (b.readUInt32LE(0) !== note.no || b.readUInt32LE(4) !== buf.length) break; buf = Buffer.concat([buf, b.subarray(8)]); }
ok(buf.length === note.size, `fetched whole in ${Date.now() - t0} ms`); if (keep) writeFileSync(keep, buf);
ok(buf.toString('latin1', 0, 4) === 'SWR1', 'its name'); const hl = buf.readUInt32LE(4), h = JSON.parse(buf.toString('utf8', 8, 8 + hl)); let o = 8 + hl; const sec = h.size.map(n => { const b = buf.subarray(o, o + n); o += n; return b; }); ok(o === buf.length, 'the sections fill it');
const [D, S, E, M, I, F] = sec; console.log(`        ${h.len} s, ${h.ships.length} ships, ${S.length / 36} shots, ${E.length / 40} events, sizes ${h.size}`);
let d = 0; const des = {}; for (const [c, n] of h.designs) { des[c] = JSON.parse(D.toString('utf8', d, d + n)); d += n; } ok(h.ships.every(s => des[s[0]]), 'every ship has its design'); ok(h.ships[note.me][2] === 0, 'it knows which one is ours');
ok(S.length % 36 === 0 && E.length % 40 === 0 && I.length % 8 === 0, 'whole records');
let shots = true; for (let i = 0; i < S.length; i += 36) shots &&= S.readFloatLE(i + 4) > S.readFloatLE(i) && (S.readUInt16LE(i + 8) < h.ships.length || S.readUInt16LE(i + 8) === 65535); ok(shots && S.length > 0, 'shots end after they begin, and somebody fired them');
const was = {}; let worst = 0, pics = 0, tur = true;
for (let i = 0; i < I.length; i += 8) { const t = I.readFloatLE(i); let p = I.readUInt32LE(i + 4); const n = F.readUInt16LE(p); p += 2; pics++;
  for (let k = 0; k < n; k++) { const w = F.readUInt16LE(p), f = j => F.readFloatLE(p + 2 + 4 * j), x = [f(0), f(1), f(2)], v = [f(3), f(4), f(5)], nt = F[p + 40], nb = F[p + 41]; tur &&= nt === des[h.ships[w][0]].mods.filter(m => m.type === 'turret').length || nt === 0; if (was[w]) { const dt = t - was[w].t, e = Math.hypot(...x.map((a, j) => a - was[w].x[j] - (v[j] + was[w].v[j]) / 2 * dt)); worst = Math.max(worst, e); } was[w] = { t, x, v }; p += 42 + nt * 4 + nb * 6; }
  const m = F.readUInt16LE(p), c = F.readUInt16LE(p + 2); p += 4 + (m + c) * 36; if ((i + 8 < I.length ? I.readUInt32LE(i + 12) : F.length) !== p) { ok(false, `picture ${i / 8} has the wrong length`); break; } }
ok(tur, 'every turret is there'); ok(worst < 60, `between two pictures nobody jumps: ${worst.toFixed(1)} m`); ok(pics > h.len * 2, `${pics} pictures`);
let p = 0, full = 0, fl = 0; while (p < M.length) { const n = M.readInt32LE(p + 6), l = M.readUInt32LE(p + 10); if (n < 0) full++; else fl += n; p += 14 + l; } ok(p === M.length && full === h.ships.length, `armour of ${full} ships, ${fl} cells changed`);
ws.send(`reel ${note.no} ${note.size}`); await nap(200); const n = bits.length; ws.send(`reel ${note.no} 0`); await nap(400); ok(bits.length === n, 'after the last piece it is forgotten');
ws.send('reel -1 0'); ws.send('reel 99999999999999999999 -5'); ws.send('reel'); await nap(300); ok(ws.readyState === 1, 'nonsense does no harm');
console.log(bad ? `${bad} FAIL` : 'all good'); process.exit(bad ? 1 : 0);
