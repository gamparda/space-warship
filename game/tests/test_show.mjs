// A tablet asks what a refitted ship would be like, before joining.   node test_show.mjs PORT
const url = `ws://127.0.0.1:${process.argv[2] ?? 8080}/ws`; let bad = 0; const check = (c, s) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${s}`); bad += !c; };
const ask = (...q) => new Promise(r => { const got = [], w = new WebSocket(url), t = setTimeout(() => { w.close(); r([got, false]); }, 1500); w.onopen = () => q.forEach(m => w.send(m)); w.onmessage = e => { got.push(JSON.parse(e.data)); if (q.length == 1) { clearTimeout(t); w.close(); r([got, false]); } }; w.onclose = () => { clearTimeout(t); r([got, true]); }; });
const [a] = await ask('show 0123'); check(a[0]?.t == 'design' && a[0].opt.join('') == '0123' && a[0].cells.length > 1000, 'a cruiser');
const [b] = await ask('show 01012302'); check(b[0]?.opt.join('') == '01012302' && b[0].k == 1 && b[0].stat.g > 0, 'the 8 km ship');
const [b2] = await ask('show 01012302'); check(JSON.stringify(b2) == JSON.stringify(b), 'the same again');
for (const q of ['show', 'show 11', 'show 0124', 'show 012', 'show 0123456789', 'show ../../x']) { const [g, shut] = await ask(q); check(g.length == 0 && shut, `refused: ${q}`); }
const [c] = await ask('show 11012302'); check(c.length == 0, 'two of the same choice: no answer');
const [d] = await ask('show 0123', 'show 0122'); check(d.length == 1, 'one answer for each connection');
const [e] = await ask('show 0123', 'class 0', 'refit 0 1 2 3', 'join T'); check(e.filter(m => m.t == 'hello').length == 1, 'can still join afterwards');
console.log(bad ? `${bad} FAILED` : 'all passed'); process.exit(bad);
