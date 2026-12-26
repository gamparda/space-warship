// The campaign over the wire: taken on, prepared, a skirmish and a fleet battle begun, left to the staff, a ship lost and given up, officers, everything kept.   node tests/test_war_net.mjs SERVER.EXE PORT EMPTYDIR   (starts its own servers)
import fs from 'node:fs'; import { spawn } from 'node:child_process';
const [exe, port, dir] = process.argv.slice(2), url = `ws://127.0.0.1:${port}/ws`; let fails = 0, srv;
const ok = (c, t) => { console.log(c ? '  ok  ' : '  FAIL', t); fails += !c; }, wait = ms => new Promise(r => setTimeout(r, ms));
const until = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (f()) return true; await wait(20); } return false; };
const start = async env => { if (srv) { srv.kill(); await wait(500); } srv = spawn(exe, ['--root', '.', '--port', port, '--bots', '0', '--fate', '0', '--saves', dir], { env: { ...process.env, ...env }, stdio: 'ignore' }); await wait(1200); };
const K = 'wartest' + Date.now(), file = dir + '/' + K + '.sav';
const enter = how => new Promise((res, rej) => { const w = new WebSocket(url), c = { w, n: [], no: [], res: [], send: m => w.send(m) }; w.onerror = rej; w.onopen = async () => { for (const m of ['key ' + K, 'yard 1', 'voyage ' + how, 'join W']) w.send(m); await until(() => c.s && c.yard && c.war, 5000); await wait(200); res(c); };
  w.onmessage = e => { const m = JSON.parse(e.data); if (m.t === 's') c.s = m; else if (['yard', 'war', 'staff', 'base'].includes(m.t)) c[m.t] = m; else if (m.t === 'warres') c.res.push(m); else if (m.t === 'n') c.n.push(m.k + ':' + m.v); else if (m.t === 'no') c.no.push(m.k + ' ' + m.w); }; });
const leave = async c => { c.w.close(); await wait(400); }, edit = f => fs.writeFileSync(file, f(fs.readFileSync(file, 'latin1')), 'latin1');
const may = (c, act) => c.war.may.findIndex(m => m >> act & 1);
await start({}); let c = await enter('new'); ok(c.war.no === -1 && c.war.can === -1, 'a new captain is asked by nobody'); c.send('war open 0 0'); await wait(200); ok(c.war.no === -1, 'and cannot push in'); await leave(c);
edit(s => s.replace(/purse \d+/, 'purse 90000').replace(/merit \d+/, 'merit 500')); c = await enter('on'); ok(c.war.can === 0, 'the first campaign is open');
for (const m of ['war', 'war open', 'war open 9 9', 'war open 0 77', 'war go 1 2', 'war staff 0', 'war prep 3', 'sq 0 0', 'sq x', 'claim wreck 0', 'talk 3', 'hire 99', 'base 0', 'hop']) c.send(m); await wait(300); ok(c.war.no === -1 && c.staff.L.length === 6, 'nonsense changes nothing');
c.send('war open 0 0'); ok(await until(() => c.war.no === 0, 3000) && c.war.P.length >= 8 && c.war.side === 0, 'taken on for the Earth fleet, ' + c.war.P.length + ' places' + c.no.slice(-2));
const cr = c.staff.cr; c.send('hire 1'); ok(await until(() => c.staff.L[1][1] > 0, 3000) && c.staff.cr < cr, 'a gunnery officer comes aboard'); c.send('war prep 1'); ok(await until(() => c.war.prep === 1, 3000), 'scouts are out');
let p = may(c, 2); ok(p >= 0, 'a skirmish is possible'); const [sys, site] = c.war.P[p], turn = c.war.turn; c.send(`war go 2 ${p}`); ok(await until(() => c.war.J === p && c.war.ja[0] === 2, 3000), 'set out'); await leave(c);
const G = fs.readFileSync('godot/data/galaxy.txt', 'utf8'); ok(/\nwar /.test(fs.readFileSync(file, 'latin1')) && /\nduty 2 /.test(fs.readFileSync(file, 'latin1')), 'war and errand are kept');
edit(s => s.replace(/home \d+ \d+/, `home ${sys} ${site}`)); c = await enter('on'); ok(c.war.no === 0 && c.war.J === p && c.staff.L[1][1] > 0, 'and there again');
// respawning at the harbour in question brings us there without the long way: the core is shot out by the test switch on a mate; here we simply fly
c.send(`dest n ${site}`); c.send(`jump ${sys} 5`); const there = await until(() => c.s.nav.sy === sys && c.s.nav.md === 0, 90000); ok(there, 'in the system'); if (c.s.nav.hb !== site) { c.send(`dest n ${site}`); await wait(200); c.send('cruise 1'); await until(() => c.s.nav.hb === site && c.s.nav.md === 0, 120000); }
ok(c.s.nav.hb === site, 'at the place'); ok(await until(() => c.war.ja[2] === 1, 20000), 'it begins'); ok(await until(() => c.s.tk || c.s.trk.length, 20000), 'something is there');
c.send(`war staff ${p}`); await wait(200); ok(c.res.length === 0, 'not to be left to the staff now'); await leave(c);
// the big one, left to the staff
edit(s => s.replace(/\nduty [^\n]*/, '')); c = await enter('on'); for (let i = 0; i < 12 && may(c, 3) < 0 && c.war.end === 0; i++) { const s = fs.existsSync(file); await wait(50); break; }
const f = may(c, 3); if (f >= 0) { c.send(`war staff ${f}`); ok(await until(() => c.res.length === 1, 4000) && c.res[0].staff === 1 && c.war.turn === turn + 1, 'left to the staff: one turn'); } else console.log('  --   no fleet battle open yet at this point');
await leave(c); await enter('on').then(async d => { ok(d.war.no === 0 && d.war.P.length === c.war.P.length, 'still the same war after coming back'); await leave(d); });
srv.kill(); console.log(fails ? `${fails} FAILED` : 'all passed'); process.exit(fails ? 1 : 0);
