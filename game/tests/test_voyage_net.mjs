// Travelling over the wire: start, fly, meet, go together, jump, dock, refit, stop and go on.   server --saves TMPDIR ; node tests/test_voyage_net.mjs PORT TMPDIR
import fs from 'node:fs';
const url = `ws://127.0.0.1:${process.argv[2]}/ws`, dir = process.argv[3]; let fails = 0;
const ok = (c, t) => { console.log(c ? '  ok  ' : '  FAIL', t); fails += !c; }, wait = ms => new Promise(r => setTimeout(r, ms));
const until = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (f()) return true; await wait(20); } return false; };
const client = (...first) => new Promise((res, rej) => { const w = new WebSocket(url), c = { w, d: {}, n: [], no: [], ask: [], send: m => w.send(m), said: k => c.n.some(x => x.k === k) }; w.onerror = rej; w.onopen = () => { for (const m of first) w.send(m); res(c); };
  w.onmessage = e => { const m = JSON.parse(e.data); if (m.t === 's') { c.s = m; c.v = m.nav; c.dark ||= m.me.dark > 0; } else if (m.t === 'design') { c.own ??= m; c.d[m.c] = m; } else if (m.t === 'n') c.n.push(m); else if (m.t === 'no') c.no.push(m); else if (m.t === 'ask') c.ask.push(m); else if (m.t === 'log') c.log = m; else if (m.t === 'refit') c.refit = m; }; });
const key = Math.random().toString(36).slice(2) + 'abcdefgh', K = x => (x + key).slice(0, 20);
const L = fs.readFileSync(new URL('../godot/data/galaxy.txt', import.meta.url), 'utf8').split('\n').map(l => l.split('|')); let sy = -1; const S = []; for (const f of L) { if (f[0] === 'S') { S.push({ n: f[2], at: f.slice(3, 6).map(Number), P: [], N: [] }); } else if (f[0] === 'P') S.at(-1).P.push(f); else if (f[0] === 'N') S.at(-1).N.push(f); }
const P = (s, n) => S[s].P.findIndex(p => p[1] === n), moon = P(0, '달'), wreck = 1;

const plain = await client('delta', 'join OLD'); await until(() => plain.s, 3000); ok(plain.s && !plain.v, 'the battle mode knows nothing of travelling');
const a = await client('delta', 'key ' + K('a'), 'voyage new', 'refit 1 0 3 2', 'join A'), b = await client('delta', 'key ' + K('b'), 'voyage new', 'join B'), c = await client('delta', 'key ' + K('c'), 'voyage new', 'class 1', 'join C'), x = await client('key ../../etc', 'voyage new', 'join X');
ok(await until(() => a.v && b.v && c.v && x.v, 4000), 'four captains set out'); ok(a.own.opt.join('') === '1032' && c.s.me.c === 1, 'each in the ship they chose'); ok(a.v.sy === 0 && a.v.hb === 0 && a.v.alt > 1e6, `at the harbour over Earth, ${(a.v.alt / 1e3).toFixed(0)} km up`);
ok(await until(() => a.v.cr === 4 && a.v.z === b.v.z, 4000), 'and find each other there'); ok(!plain.s.trk.some(t => t.n === 'A'), 'the battle next door sees none of it');
for (const m of ['dest p 9999', 'dest q 1', 'dest', 'dest n -5', 'jump 99999', 'jump -1', 'jump abc', 'cruise', 'go 1', 'work', 'refit 9 9 9 9', 'refit', 'dest p ' + '9'.repeat(400)]) x.send(m); await wait(300); ok(x.v.md === 0 && x.v.di === -1, 'nonsense orders do nothing');
a.send('jump ' + S.findIndex(s => s.n === '3C 273') + ' 5'); ok(await until(() => a.v.md === 3 && a.v.fo === 5, 1500), 'even a quasar can be folded to'); a.send('cruise 0'); ok(await until(() => a.v.md === 0, 1500), 'or left alone'); await wait(300); b.ask.length = c.ask.length = 0;

a.send('dest p ' + moon); a.send('cruise 1'); ok(await until(() => a.v.md === 1 && b.ask.length === 1 && c.ask.length === 1, 1500), 'A charges for the Moon, the others are asked'); ok(b.ask[0].n === 'A', 'by name'); b.send('go 1'); await wait(200); a.send('radar 1'); a.send('free 1');
ok(await until(() => a.v.md === 2, 16000), `under way`); await wait(300); ok(b.v.z === a.v.z && b.v.md === 2 && c.v.z !== a.v.z && c.v.md === 0 && a.v.cr === 2, 'B came along, C stayed');
// C meanwhile goes to another star, X refits at the berth
const near = S.findIndex(s => s.n === '프록시마'); c.send('jump ' + near + ' 1'); x.send('dock 1'); x.send('refit 0 3 1 3 0 2 2 3'); ok(await until(() => x.refit && x.s.me.c === x.refit.c && x.d[x.refit.c].opt.length === 8, 3000), 'X leaves the dock in a different, bigger ship'); x.send('dock'); ok(await until(() => x.said('docked'), 2000), 'and is made good as new');
let fast = 0; ok(await until(() => { fast = Math.max(fast, a.v.sp); return a.v.md === 0; }, 80000), 'let go again'); ok(a.said('there') && a.v.b === moon && a.v.alt > 3e5 && a.v.alt < 1e6, `at the Moon, ${(a.v.alt / 1e3).toFixed(0)} km up, top speed ${(fast / 3e8).toFixed(2)} c`); ok(b.v.b === moon && b.v.z === a.v.z, 'both of them');
ok(await until(() => c.said('arrive'), 60000) && c.v.sy === near, 'C is at Proxima'); ok(c.log.been.includes(near) && c.log.been.includes(0), 'and has it in the log'); ok(c.dark, 'blind for a moment');
const o = c.v.o, home = a.v.o; for (const q of [a, b, c, x]) q.w.close(); await wait(500); const files = fs.readdirSync(dir); ok(files.length === 3 && files.every(f => /^[a-z0-9]+\.sav$/.test(f)), `three logs kept, none for the bad name: ${files.length}`);
const c2 = await client('delta', 'key ' + K('c'), 'voyage on', 'join C'), a2 = await client('delta', 'key ' + K('a'), 'voyage on', 'join A'); await until(() => c2.v && a2.v && c2.log && a2.log, 3000);
ok(c2.v.sy === near && c2.s.me.c === 1 && Math.hypot(...c2.v.o.map((v, i) => v - o[i])) < 1e6, 'C goes on where it stopped'); ok(a2.v.sy === 0 && a2.own.opt.join('') === '1032' && Math.hypot(...a2.v.o.map((v, i) => v - home[i])) < 1e6, 'so does A, in the refitted ship');
a2.w.close(); await wait(200); fs.writeFileSync(dir + '/' + K('a') + '.sav', 'space-warship 1\nat 77777 nan 0 0\nship 9 9 9'); const a3 = await client('key ' + K('a'), 'voyage on', 'join A'); await until(() => a3.v, 3000); ok(a3.v && a3.v.sy === 0 && a3.v.hb === 0, 'a broken log starts afresh');
console.log(fails ? `${fails} FAILED` : 'ALL PASSED'); process.exit(fails ? 1 : 0);
