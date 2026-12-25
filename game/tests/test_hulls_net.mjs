// The destroyer and the sniper over the wire: chosen, flown, kept, and changed at a harbour.   server --bots 0 --saves EMPTYDIR ; node tests/test_hulls_net.mjs PORT
const url = `ws://127.0.0.1:${process.argv[2]}/ws`; let fails = 0;
const ok = (c, t) => { console.log(c ? '  ok  ' : '  FAIL', t); fails += !c; }, wait = ms => new Promise(r => setTimeout(r, ms));
const until = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (f()) return true; await wait(20); } return false; };
const client = (...first) => new Promise((res, rej) => { const w = new WebSocket(url), c = { w, d: {}, send: m => w.send(m) }; w.onerror = rej; w.onopen = () => { for (const m of first) w.send(m); res(c); };
  w.onmessage = e => { const m = JSON.parse(e.data); if (m.t === 's') c.s = m; else if (m.t === 'design') { c.own ??= m; c.d[m.c] = m; } }; });
const moor = async c => { if ([5, 8].includes(c.s.nav.dk?.ph)) return; c.send("dock 1"); ok(await until(() => [5, 8].includes(c.s.nav.dk?.ph), 9000), "made fast"); };
const up = async c => { await until(() => c.s && c.own, 5000); return c; };
const x = await up(await client('class 99', 'class -1', 'join X')); ok(x.own.k === 0, 'nonsense gives the cruiser'); x.w.close();
const a = await up(await client('class 2', 'join A')), b = await up(await client('class 3', 'join B'));
ok(a.own.k === 2 && a.own.has.dash && a.own.has.torp && !a.own.has.spinal && a.s.me.trn === 4, 'the destroyer: dash, four torpedoes, no big gun'); ok(b.own.k === 3 && b.own.has.spinal && !b.own.has.dash && !b.own.has.torp, 'the sniper: its gun'); ok(!a.own.opt.length && !b.own.opt.length, 'nothing to refit on either');
a.send('thr 1'); await wait(2600); const g = a.s.me.g; a.send('dash'); b.send('dash'); await wait(900); ok(a.s.me.g > 2 * g && a.s.me.dt > 0 && a.s.me.dcd > 0, `dash: ${g} g, then ${a.s.me.g} g`); ok(b.s.me.dt === 0, 'not for the sniper'); a.w.close(); b.w.close();
const K = 'key hullstest' + Date.now(); let v = await up(await client(K, 'voyage new', 'class 3', 'join V')); ok(v.own.k === 3 && v.s.nav, 'a voyage in the sniper'); v.send('save'); await wait(200); v.w.close(); await wait(300);
v = await up(await client(K, 'voyage on', 'class 0', 'join V')); ok(v.own.k === 3, 'it is kept'); ok(v.s.nav.hb >= 0, 'at a harbour');
for (const [m, k] of [['refit 2', 2], ['refit 1', 1], ['refit 0 0 0 0', 0], ['refit 2', 2]]) { await moor(v); v.send(m); ok(await until(() => v.d[v.s.me.c]?.k === k, 4000), `${m}: hull ${k}`); }
v.w.close(); await wait(300); v = await up(await client(K, 'voyage on', 'join V')); ok(v.own.k === 2, 'the destroyer is kept too'); v.w.close();
console.log(fails ? `${fails} FAILED` : 'ALL PASSED'); process.exit(fails);
