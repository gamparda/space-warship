// What the yard asks for: by the damage, by what is in the purse, and never cheaper to go down.   node tests/test_mend_net.mjs PORT SAVEDIR   (server: --bots 0 --fate 0 --saves SAVEDIR)
import fs from 'fs';
const url = `ws://127.0.0.1:${process.argv[2]}/ws`, dir = process.argv[3]; let fails = 0; const ok = (b, s) => { console.log(b ? 'ok   ' : 'FAIL ', s); fails += !b; }, wait = t => new Promise(r => setTimeout(r, t));
const until = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (f()) return true; await wait(20); } return false; };
const id = Date.now(), file = dir + '/mendtest' + id + '.sav', enter = how => new Promise((res, rej) => { const w = new WebSocket(url), c = { w, n: [], no: [], send: m => w.send(m) }; w.onerror = rej; w.onopen = () => { for (const m of ['key mendtest' + id, 'voyage ' + how, ...(how === 'new' ? ['yard 1'] : []), 'join M']) w.send(m); };
  w.onmessage = e => { const m = JSON.parse(e.data); if (m.t === 's') { c.s = m; if (!c.up) { c.up = 1; setTimeout(() => res(c), 200); } } else if (m.t === 'yard') c.yard = m; else if (m.t === 'n') c.n.push(m); else if (m.t === 'no') c.no.push(m.w); }; });
const leave = async c => { c.send('save'); await wait(200); c.w.close(); await wait(400); }, edit = f => fs.writeFileSync(file, f(fs.readFileSync(file, 'latin1')), 'latin1');
const dock = async c => { c.n = []; c.send('dock 1'); await until(() => c.n.some(x => x.k === 'docked'), 8000); await wait(150); return c.n.find(x => x.k === 'docked'); };
const parts = c => c.s.me.nav?.pa ?? c.s.nav?.pa, hurt = s => s.replace(/hull (\d+)/, (_, h) => 'hull ' + [...h].map(x => x === '9' ? '6' : x).join(''));      // every cell at two thirds
const as = (cr, pa) => s => hurt(s).replace(/purse \d+/, 'purse ' + cr).replace(/(ship \d+ \d+) \d+/, '$1 ' + pa);
let c = await enter('new'); await leave(c); edit(s => as(300, 0)(s)); c = await enter('on'); let d = await dock(c); ok(d && d.v === 0 && !d.left && c.yard.cr === 300 && parts(c) === 3, `the first boat: for nothing (${JSON.stringify(d)}, ${parts(c)} parts)`); await leave(c);
edit(s => s.replace(/ship \d+ \d+/, 'ship 0 0').replace(/hull .*/, 'hull').replace(/\nups.*/, '\nups')); c = await enter('on'); await leave(c);
edit(as(9000, 0)); c = await enter('on'); d = await dock(c); ok(d && d.v > 900 && d.v < 2000 && !d.left && d.parts === 3 && c.yard.cr === 9000 - d.v && parts(c) === 3, `a cruiser at two thirds: ${JSON.stringify(d)}`); const all = d?.v - 3 * d?.each;
c.send('undock 1'); await wait(500); d = await dock(c); ok(d && d.v === 0 && !d.left, 'and nothing the second time'); await leave(c);
edit(as(200, 0)); c = await enter('on'); d = await dock(c); ok(d && d.v === 200 && d.left === all - 200 && d.parts === 0 && c.yard.cr === 0, `with 200 cr: ${JSON.stringify(d)}`); c.no = []; c.send('hull 5'); ok(await until(() => c.no.includes('broken'), 2000), 'no other ship before that is paid'); await leave(c);
c = await enter('on'); ok(c.s.me.alive === 1 && c.yard.cr === 0, 'kept as she was'); await leave(c);
console.log(fails ? 'FAILED' : 'ALL PASSED'); process.exit(fails ? 1 : 0);
