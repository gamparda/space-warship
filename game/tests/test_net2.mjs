// Titan over the wire: classes, damage deltas, missiles, phantoms that do not give themselves away.   node tests/test_net2.mjs PORT
const url = `ws://127.0.0.1:${process.argv[2]}/ws`; let fails = 0;
const ok = (c, t) => { console.log(c ? '  ok  ' : '  FAIL', t); fails += !c; }, wait = ms => new Promise(r => setTimeout(r, ms));
const until = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (f()) return true; await wait(20); } return false; };
const client = (name, pre) => new Promise((res, rej) => { const w = new WebSocket(url), c = { w, s: null, ev: [], d: {}, live: {}, n: 0, bytes: 0, max: 0, bad: 0, send: m => w.send(m) }; w.onerror = rej; w.onopen = () => { pre.forEach(m => w.send(m)); w.send('join ' + name); res(c); };
  w.onmessage = e => { const m = JSON.parse(e.data); c.bytes += e.data.length; if (m.t === 's') { c.s = m; c.n++; c.max = Math.max(c.max, e.data.length); } else if (m.t === 'hello') c.id = m.i; else if (m.t === 'design') c.d[m.c] = m; else if (m.t === 'e') c.ev.push(m);
    else if (m.t === 'mask') { if (!c.d[m.c]) c.bad++; c.live[m.i] = new Set([...m.b].flatMap((h, i) => [0, 1, 2, 3].filter(b => parseInt(h, 16) >> b & 1).map(b => i * 4 + b))); }
    else if (m.t === 'flip') { const L = c.live[m.i]; if (!L) c.bad++; else for (const i of m.f) L.has(i) ? L.delete(i) : L.add(i); } }; });
const a = await client('TITAN', ['delta', 'class 1', 'class 99', 'class x']), b = await client('CRUISER', ['delta', 'class 0']);
ok(await until(() => a.s && b.s && a.d[1] && b.d[0], 3000), 'both joined in their classes'); ok(a.s.me.c === 1 && b.s.me.c === 0 && a.s.me.tur.length === 16, 'titan has 16 batteries');
ok(!b.d[1], 'nobody is told a titan is here yet'); for (const c of [a, b]) c.send('radar 1');
const T = c => c.s.trk.find(t => t.l >= 1);
ok(await until(() => T(a) && T(b), 6000), 'contacts'); a.send('target ' + T(a).i); b.send('target ' + T(b).i);
ok(await until(() => T(b)?.l >= 3 && T(a)?.l >= 3, 25000), 'mutual solutions'); ok(b.d[1] && b.live[T(b).i]?.size > 16000, 'titan hull arrives'); ok(T(b).c === 1, 'class visible');
b.send('missile'); a.send('oracle 1'); a.send('field 1'); a.send('nano 1'); ok(await until(() => b.s.ms.length >= 5, 5000), 'missiles in flight'); ok(await until(() => a.s.ms.some(m => m[10] === 2), 2000), 'titan sees them coming');
ok(await until(() => a.s.me.fld > .9, 6000), 'field up'); ok(await until(() => a.s.me.fut?.length === 5, 3000), 'prediction of the target');
ok(await until(() => a.ev.some(e => e.y === 'intercept'), 25000), 'point defence fires');
const real = T(b).i, old = new Set(b.s.trk.map(t => t.i)); a.send('phantom');
ok(await until(() => a.s.ph.length === 3 && b.ev.some(e => e.y === 'phantom'), 3000), 'phantoms out'); ok(b.ev.filter(e => e.y === 'phantom').every(e => e.f === -1 && e.o === -1), 'event names nobody'); ok(a.s.me.i !== undefined, `own name now ${a.s.me.i}`);
ok(await until(() => b.s.trk.filter(t => t.l >= 2).length === 4, 12000), 'cruiser sees four titans'); ok(b.s.me.tgt === -1, 'lock lost');
const keys = b.s.trk.map(t => Object.keys(t).join()); ok(new Set(keys).size === 1, 'the four look the same on the wire'); void real; void old;
await until(() => a.s.trk.some(t => t.l >= 3), 15000); a.send('missile'); a.send('free 1'); ok(await until(() => b.ev.some(e => e.y === 'hit' && e.o === b.s.me.i), 45000), 'cruiser is hit');
await wait(300); const own = b.s.me.mods, D = b.d[0], L = b.live[b.s.me.i]; const tot = {}, liv = {}; D.owner.forEach((o, i) => { if (o >= 0) { tot[o] = (tot[o] || 0) + 1; if (L.has(i)) liv[o] = (liv[o] || 0) + 1; } });
ok(own.every(([e], k) => { const f = (liv[k] || 0) / tot[k]; return Math.abs((f >= .4 ? f : 0) - e) < .02; }), 'delta damage map agrees with the server');
ok(a.bad + b.bad === 0, 'designs always precede masks'); const n0 = a.n, y0 = a.bytes; await wait(1500); ok((a.n - n0) >= 25, `rate ${((a.n - n0) / 1.5).toFixed(0)}/s, ${((a.bytes - y0) / 1500).toFixed(0)} kB/s, largest snapshot ${(a.max / 1024).toFixed(0)} kB`);
a.w.close(); b.w.close(); await wait(200); console.log(fails ? `FAILED ${fails}` : 'ALL PASSED'); process.exit(fails ? 1 : 0);
