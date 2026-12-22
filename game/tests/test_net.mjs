// Two real clients against a real server: visibility rules, combat, hostile input.   node tests/test_net.mjs PORT
import net from 'node:net';
const port = +process.argv[2], url = `ws://127.0.0.1:${port}/ws`; let fails = 0;
const ok = (c, t) => { console.log(c ? '  ok  ' : '  FAIL', t); fails += !c; }, wait = ms => new Promise(r => setTimeout(r, ms));
const until = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (f()) return true; await wait(20); } return false; };
const client = name => new Promise((res, rej) => { const w = new WebSocket(url), c = { w, s: null, ev: [], masks: {}, n: 0, send: m => w.send(m) }; w.onerror = rej; w.onopen = () => { w.send('join ' + name); res(c); };
  w.onmessage = e => { const m = JSON.parse(e.data); if (m.t === 's') { c.s = m; c.n++; } else if (m.t === 'hello') c.id = m.i; else if (m.t === 'design') c.d = m; else if (m.t === 'mask') c.masks[m.i] = m; else if (m.t === 'e') c.ev.push(m); }; });
const raw = data => new Promise(r => { const s = net.connect(port, '127.0.0.1', () => s.write(data)); let b = ''; s.on('data', d => b += d); s.on('close', () => r(b)); s.on('error', () => r(b)); setTimeout(() => s.destroy(), 700); });
const up = "GET /ws HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\n";

const ask = async (q, n = 8) => { const p = await raw(q).catch(() => ''); return p || n < 1 ? p : ask(q, n - 1); };   // web filters on this PC (AdGuard) drop some requests without any answer, also those to other servers
const [page, evil, trav, acc] = await Promise.all([ask('GET / HTTP/1.1\r\nHost: x\r\n\r\n'), ask(up + 'Origin: http://evil.example\r\n\r\n'), ask('GET /../data/spine.ship HTTP/1.1\r\nHost: x\r\n\r\n'), ask(up + '\r\n')]);
ok(page.includes('200 OK') && page.includes('client.js'), 'serves the client'); ok(evil.includes('403'), 'other websites are refused'); ok(trav.includes('404'), 'no path traversal'); ok(acc.includes('s3pPLMBiTxaQ9kYGzzhZRbK+xOo='), 'RFC 6455 handshake');
const a = await client('하늘"<b>'), b = await client('BRAVO');
ok(await until(() => a.s && b.s && a.id && b.id && a.d, 2000), 'both joined'); await wait(400);
let t = () => a.s.trk.find(x => x.i === b.id), u = () => b.s.trk.find(x => x.i === a.id);
ok(t() && t().l === 1 && !t().p && !t().q && !t().n, 'passive contact: bearing only, no position leaked'); ok(!a.masks[b.id], 'no damage data leaked');
a.send('target ' + b.id); a.send('radar 1');
ok(await until(() => t()?.l >= 3, 15000), 'radar lock reaches fire solution'); ok(!!a.masks[b.id] && t().q, 'hull image arrives with the solution'); ok(!t().mods, 'internals still hidden');
ok(u().l < 3 && !u().n, 'the target has no solution on us');
ok(u()?.n === '하늘b' || b.s.trk.every(x => !x.n), 'name is sanitised'); b.send('radar 1'); b.send('target ' + a.id); ok(await until(() => u()?.n, 15000) && u().n === '하늘b', `name seen as ${u()?.n}`); b.send('radar 0'); a.send('free 1');          // before the first shot: later its power or the whole ship may be gone
const n0 = a.n; await wait(1000); const rate = a.n - n0; ok(rate >= 17 && rate <= 23, `snapshot rate ${rate}/s`);
for (const m of ['thr nan', 'thr 1e999', 'aim 0 0 0', 'aim inf 1 1', 'aim', 'part 99999', 'part -7', 'target 4242', 'zzz', '', 'x'.repeat(4000), 'respawn', 'join again']) a.send(m);
await raw(up + '\r\n' + '\xff\xff\xff\xff'); await raw('\0'.repeat(20000)); for (let i = 0; i < 2000; i++) b.send('ping');
a.send('target ' + b.id); await wait(500); ok([...a.s.me.p, ...a.s.me.q].every(Number.isFinite), 'survives garbage and floods');
ok(await until(() => a.ev.some(e => e.y === 'hit' && e.o === b.id) && b.ev.some(e => e.y === 'hit' && e.o === b.id), 25000), 'turret hits are seen by both sides');
ok(await until(() => t()?.l === 4 && t().mods, 15000), 'component lock reveals modules');
a.send('gun 1'); await until(() => a.s.me.gerr >= 0 && a.s.me.gerr < 3e-4, 45000); a.send('spinal');
ok(await until(() => a.ev.some(e => e.y === 'spinal'), 5000), 'spinal gun fires'); ok(await until(() => a.s.me.dark > 0, 500), 'blackout follows'); ok(await until(() => b.ev.some(e => e.y === 'hit' && e.sp), 12000), 'spinal hit lands');
b.w.close(); ok(await until(() => !t(), 2000), 'disconnect removes the ship'); a.w.close(); await wait(200);
console.log(fails ? `FAILED ${fails}` : 'ALL PASSED'); process.exit(fails ? 1 : 0);
