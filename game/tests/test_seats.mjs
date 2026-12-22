// One address may hold six seats, others still get in.   node tests/test_seats.mjs ws://127.0.0.1:PORT/ws  
import net from 'node:net'; const u = new URL(process.argv[2]);
const ask = ip => new Promise(r => { const s = net.connect(u.port, u.hostname, () => s.write(`GET ${u.pathname} HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\nX-Forwarded-For: ${ip}\r\n\r\n`)); s.once('data', d => r(+d.toString().split(' ')[1])); s.on('error', () => r(0)); });
const got = []; for (let i = 0; i < 8; i++) got.push(await ask('198.51.100.7')); const other = await ask('198.51.100.8');
const good = got.filter(x => x === 101).length === 6 && got.at(-1) === 429 && other === 101; console.log(got.join(' '), '| other', other, good ? 'ALL PASSED' : 'FAILED'); process.exit(good ? 0 : 1);
