// The explorer's log and the ruins over the wire. Starts its own server on 48900 with an empty save folder and writes captains that lie beside a ruin.   node tests/test_ruin_net.mjs [SAVEDIR] [server.exe]
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { fileURLToPath } from 'node:url';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), dir = process.argv[2] ?? fs.mkdtempSync(path.join(os.tmpdir(), 'ruin')), exe = process.argv[3] ?? path.join(root, 'build', 'server.exe'), port = 48900 + Math.floor(Math.random() * 50);
let fails = 0; const ok = (c, t) => { console.log(c ? '  ok  ' : '  FAIL', t); fails += !c; }, wait = ms => new Promise(r => setTimeout(r, ms));
const until = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (f()) return true; await wait(20); } return !!f(); };
fs.mkdirSync(dir, { recursive: true }); const srv = spawn(exe, ['--root', root, '--port', port, '--bots', '0', '--fate', '0', '--saves', dir], { stdio: 'ignore' }); process.on('exit', () => srv.kill());
// where the ruins are, as sim/almanac.cpp finds them: the first signal, or else the first wreck of the system
const names = ['리치', '느린 펄서 J0901', '궁수자리 A*', '오메가 센타우리', '독거미성운', 'J0313-1806'], where = names.map(() => null); let cur = null, sites = [];
const shut = () => { const i = cur ? names.indexOf(cur.name) : -1; if (i >= 0) { const k = sites.find(s => s.k === 4) ?? sites.find(s => s.k === 1); where[i] = { sys: cur.id, p: k?.p }; } };
for (const l of fs.readFileSync(path.join(root, 'godot/data/galaxy.txt'), 'utf8').split('\n')) { const f = l.trimEnd().split('|'); if (f[0] === 'S') { shut(); cur = { id: +f[1], name: f[2] }; sites = []; } else if (f[0] === 'N') sites.push({ k: +f[1], p: [+f[3], +f[4], +f[5]] }); } shut();
ok(where.every(w => w?.p), 'all six are in the galaxy: ' + where.map(w => w?.sys));
const all = [];
async function join(key, voyage = 'on') {
    let w; for (let i = 0; i < 50; i++) { w = new WebSocket(`ws://127.0.0.1:${port}/ws`); if (await new Promise(r => { w.onopen = () => r(true); w.onerror = () => r(false); })) break; await wait(150); }
    const c = { w, no: [], n: [], ruin: [], alm: [], send: m => w.send(m) }; all.push(c);
    w.onmessage = e => { const m = JSON.parse(e.data); if (m.t === 's') c.s = m; else if (m.t === 'ruin') c.ruin.push(m); else if (m.t === 'alm') c.alm.push(m); else if (m.t === 'n') c.n.push(m.k + ':' + m.v); else if (m.t === 'no') c.no.push(m.k + ':' + m.w); else if (m.t === 'yard') c.cr = m.cr; else if (m.t === 'jobs') c.jobs = m; };
    for (const m of ['key ' + key, 'voyage ' + voyage, 'yard 1', 'class 5', 'join M']) w.send(m); await until(() => c.s && c.alm.length, 6000); return c;
}
const leave = async c => { c.send('save'); await wait(150); c.w.close(); await wait(350); }, file = k => path.join(dir, k + '.sav');
const lay = (key, i, extra, off = 5000) => { const { sys, p } = where[i]; fs.writeFileSync(file(key), fs.readFileSync(file('base1234567890ab'), 'utf8').split('\n').filter(l => !/^(alm|ruins)/.test(l)).map(l => l.startsWith('at ') ? `at ${sys} ${p[0] + off} ${p[1]} ${p[2]}` : l === 'end' && extra ? extra + '\nend' : l).join('\n')); };

let c = await join('base1234567890ab', 'new'); ok(c.alm.length && c.alm[0].L.length === 0, 'a new captain has an empty log'); c.send('enter'); ok(await until(() => c.no.length, 2000), 'no ruin at the harbour'); c.send('find 0'); ok(await until(() => c.no.includes('find:empty'), 2000), 'nothing to find outside'); ok(!c.s.nav.rn, 'and nothing in reach'); await leave(c);
let t = fs.readFileSync(file('base1234567890ab'), 'utf8'); ok(/\nalm alm1/.test(t) && /\nruins 0 0 0 0 0 0\n/.test(t), 'both lines are in the save');

lay('ruin1234567890ab', 0); c = await join('ruin1234567890ab'); ok(c.s?.nav.sy === where[0].sys, 'an old save without those lines loads'); ok(c.alm[0].L.length === 0, 'its log is empty'); ok(await until(() => c.s.nav.rn, 2000) && c.s.nav.rn[0] === 0 && c.s.nav.rn[1] === 0, 'the ruin is in reach: ' + c.s.nav.rn);
const cr0 = c.cr, me0 = c.jobs.merit; c.send('find 0'); await wait(200); ok(c.no.includes('find:empty'), 'not from outside'); c.no = [];
c.send('enter'); ok(await until(() => c.ruin.length, 2000) && c.ruin[0].k === 'in' && c.ruin[0].i === 0, 'inside'); c.send('find 7'); c.send('find -1'); c.send('find x'); await wait(200); ok(c.no.length === 3, 'no such things'); c.no = [];
c.send('find 2'); c.send('find 1'); await wait(300); ok(c.ruin.filter(r => r.k === 'find').length === 1 && c.no.length === 1, 'one at a time'); await wait(1500); c.send('find 2'); await wait(200); ok(c.no.length === 2, 'each only once: ' + c.no + ' ' + JSON.stringify(c.ruin) + ' ' + JSON.stringify(c.s.nav).slice(0, 700));
c.send('exit'); await wait(100); c.no = []; c.send('find 1'); await wait(200); ok(c.no.length === 1, 'not after leaving'); await leave(c);
c = await join('ruin1234567890ab'); ok(await until(() => c.s.nav.rn, 2000) && c.s.nav.rn[1] === 4, 'what was found is kept: ' + c.s.nav.rn); ok(c.cr === cr0 + 250 , `paid ${cr0} -> ${c.cr}`);
c.send('enter'); await until(() => c.ruin.length, 2000); for (const k of [0, 1, 3, 4]) { c.send('find ' + k); await wait(1650); }
ok(c.ruin.some(r => r.k === 'done' && r.v === 1 && r.m === 31), 'the last one completes it'); ok(c.alm.some(a => a.new.includes(73)) && c.alm.at(-1).L.some(e => e[0] === 73 && e[1] === where[0].sys), 'and its card in the log'); ok(!c.ruin.some(r => r.k === 'signal'), 'nobody calls yet'); await until(() => c.jobs.merit > me0, 1000); ok(c.jobs.merit === me0 + 30, 'merit +30');
const cards = c.alm.flatMap(a => a.new); ok(new Set(cards).size === cards.length, 'no card twice: ' + cards); ok(c.cr >= cr0 + 5 * 250 + 2000 + 240, 'credits ' + c.cr);
const n = c.alm.length; c.send('alm'); ok(await until(() => c.alm.length > n, 1000) && c.alm.at(-1).new.length === 0 && c.alm.at(-1).L.length === cards.length, 'the log on request'); await leave(c);
c = await join('ruin1234567890ab'); ok(c.alm[0].L.length === cards.length && c.alm[0].new.length === 0, 'the log is kept'); ok(await until(() => c.s.nav.rn, 2000) && c.s.nav.rn[1] === 31, 'finished stays finished'); c.send('enter'); ok(await until(() => c.ruin.length, 2000), 'one may go back in'); c.no = []; c.send('find 0'); await wait(200); ok(c.no.length === 1, 'but it pays no more');
c.send('dest t 0'); c.send('cruise 1'); ok(await until(() => c.n.includes('thrown:0'), 25000), 'back aboard when the ship sets off'); await leave(c);

lay('four1234567890ab', 3, 'alm alm1;e97,5,-1;zz;e500,1,1\nruins 31 31 31 15 0 99999'); c = await join('four1234567890ab'); ok(await until(() => c.s.nav.rn, 2000) && c.s.nav.rn[0] === 3 && c.s.nav.rn[1] === 15, 'the fourth, one thing left'); ok(c.alm[0].L.length === 1, 'nonsense in the line is left out');
c.send('enter'); await until(() => c.ruin.length, 2000); c.send('find 4'); ok(await until(() => c.ruin.some(r => r.k === 'signal' && r.v === 5 - 1), 2000), 'after the fourth somebody calls'); await leave(c);
for (const i of [1, 2, 4, 5]) { const k = `each${i}234567890ab`; lay(k, i); c = await join(k); ok(await until(() => c.s?.nav.rn, 2000) && c.s.nav.rn[0] === i, `${names[i]}: in reach`); c.send('enter'); ok(await until(() => c.ruin.length, 2000) && c.ruin[0].i === i, '   and inside'); await leave(c); }
lay('away1234567890ab', 0, '', 60000); c = await join('away1234567890ab'); await wait(300); ok(!c.s.nav.rn, 'not from 60 km'); await leave(c);
console.log(fails ? `FAILED ${fails}` : 'ALL PASSED'); process.exit(fails ? 1 : 0);
