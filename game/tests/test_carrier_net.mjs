// The carrier over the wire: chosen, launched, seen by the other side, kept, and taken at a harbour.   server --bots 0 --saves EMPTYDIR ; node tests/test_carrier_net.mjs PORT
const url = `ws://127.0.0.1:${process.argv[2]}/ws`; let fails = 0;
const ok = (c, t) => { console.log(c ? '  ok  ' : '  FAIL', t); fails += !c; }, wait = ms => new Promise(r => setTimeout(r, ms));
const until = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (f()) return true; await wait(20); } return false; };
const client = (...first) => new Promise((res, rej) => { const w = new WebSocket(url), c = { w, d: {}, ev: {}, big: 0, send: m => w.send(m) }; w.onerror = rej; w.onopen = () => { for (const m of first) w.send(m); res(c); };
  w.onmessage = e => { const m = JSON.parse(e.data); if (m.t === 's') { c.s = m; c.big = Math.max(c.big, e.data.length); } else if (m.t === 'design') { c.own ??= m; c.d[m.c] = m; } else if (m.t === 'e') c.ev[m.y] = (c.ev[m.y] ?? 0) + 1; }; });
const moor = async c => { if ([5, 8].includes(c.s.nav.dk?.ph)) return; c.send("dock 1"); ok(await until(() => [5, 8].includes(c.s.nav.dk?.ph), 9000), "made fast"); };
const up = async c => { await until(() => c.s && c.own, 5000); return c; };
const a = await up(await client('class 4', 'join A')), b = await up(await client('class 0', 'join B'));
ok(a.own.k === 4 && a.own.has.wing === 24 && !a.own.has.spinal, 'the carrier: 24 craft, no big gun'); ok(a.s.me.rdy === 24 && a.s.me.wing === 0 && a.s.cr.length === 0, 'all on board');
ok(b.own.k === 0 && !b.own.has.wing && b.s.me.wing === undefined && Array.isArray(b.s.cr), 'the cruiser has none'); b.send('wing 1'); a.send('wing 7'); await wait(200); ok(a.s.me.wing === 3, 'nonsense is clamped'); 
a.send('wing 2'); ok(await until(() => a.s.cr.length === 24, 20000), `24 outside: ${a.s.cr.length}`); ok(a.s.cr.every(c => c.length === 13 && c.every(Number.isFinite) && c[10] === 1), 'whole and ours'); ok(a.ev.scramble === 24, `heard ${a.ev.scramble} launches`);
ok(b.s.cr.length > 0 ? b.s.cr.every(c => c[10] === 2) : true, `the other side sees ${b.s.cr.length}, hostile`); console.log('   longest message', a.big);
a.send('wing 0'); ok(await until(() => a.s.cr.length === 0, 60000), 'all home again'); ok(a.s.me.rdy + a.s.me.rrm === 24, `${a.s.me.rdy} ready, ${a.s.me.rrm} being armed`); a.w.close(); b.w.close();
const K = 'key carriertest' + Date.now(); let v = await up(await client(K, 'voyage new', 'class 4', 'join V')); ok(v.own.k === 4 && v.s.nav, 'a voyage in the carrier'); v.send('save'); await wait(200); v.w.close(); await wait(300);
v = await up(await client(K, 'voyage on', 'class 0', 'join V')); ok(v.own.k === 4, 'it is kept');
for (const [m, k] of [['refit 2', 2], ['refit 4', 4], ['refit 0 0 0 0', 0], ['refit 4', 4]]) { await moor(v); v.send(m); ok(await until(() => v.d[v.s.me.c]?.k === k, 4000), `${m}: hull ${k}`); }
v.w.close(); console.log(fails ? `${fails} FAILED` : 'ALL PASSED'); process.exit(fails);
