// Going aboard a dead ship: over to the wreck in the belt, five finds, the log, and thrown out when the own ship flies off.   server --bots 0 --fate 0 --saves EMPTYDIR ; node tests/test_hulk_net.mjs PORT
const url = `ws://127.0.0.1:${process.argv[2]}/ws`; let fails = 0;
const ok = (c, t) => { console.log(c ? '  ok  ' : '  FAIL', t); fails += !c; }, wait = ms => new Promise(r => setTimeout(r, ms));
const until = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (f()) return true; await wait(20); } return false; };
const w = new WebSocket(url), c = { n: [], no: [], ab: null }; await new Promise((r, j) => { w.onopen = r; w.onerror = j; });
w.onmessage = e => { const m = JSON.parse(e.data); if (m.t === 's') c.s = m; else if (m.t === 'jobs') c.jobs = m; else if (m.t === 'aboard') c.ab = m; else if (m.t === 'n') c.n.push(m.k + ':' + m.v); else if (m.t === 'no') c.no.push(m.w); };
for (const m of ['key hulktest' + Date.now(), 'voyage new', 'class 0', 'join M']) w.send(m);
await until(() => c.s && c.jobs, 5000); w.send('enter'); ok(await until(() => c.no.includes('nohulk'), 2000), 'no wreck at the harbour'); w.send('loot'); ok(await until(() => c.no.includes('empty'), 2000), 'nothing to take outside');
w.send(`dest n ${process.argv[3] ?? 3}`); w.send('cruise 1'); ok(await until(() => c.s.nav.md === 0 && c.s.nav.hk >= 0, 150000), `beside the wreck, ${c.s.nav.hn} things in it`); ok(c.s.nav.hn === 5, 'nobody was there before');
w.send('enter'); ok(await until(() => c.ab, 2000) && c.ab.left === 5 && c.ab.i === c.s.nav.hk, `aboard ${c.ab?.n}, kind ${c.ab?.k}`); const pa = c.s.nav.pa, me = c.jobs.merit;
w.send('loot'); w.send('loot'); ok(await until(() => c.n.includes('loot:4'), 2000), 'one thing found'); await wait(300); ok(!c.n.includes('loot:3') && c.no.filter(x => x === 'empty').length === 2, 'not two at once');
for (let k = 3; k >= 0; k--) { await wait(2700); w.send('loot'); ok(await until(() => c.n.includes('loot:' + k), 2000), 'left: ' + k); }
await wait(300); ok(c.s.nav.pa === pa + 5 && c.jobs.merit === me + 10, `parts ${pa} -> ${c.s.nav.pa}, merit ${me} -> ${c.jobs.merit}`); await wait(2600); c.no = []; w.send('loot'); ok(await until(() => c.no.includes('empty'), 2000), 'empty now'); ok(c.s.nav.hn === 0, 'and the map knows'); c.no = []; w.send('work'); ok(await until(() => c.no.length, 2000), 'no work party for an empty wreck: ' + c.no);
w.send('dest n 0'); w.send('cruise 1'); ok(await until(() => c.n.includes('thrown:0'), 40000), 'back aboard when the ship sets off'); w.send('loot'); await wait(300); ok(c.s.nav.pa === pa + 5, 'nothing more');
console.log(fails ? 'FAILED' : 'ALL PASSED'); process.exit(fails ? 1 : 0);
