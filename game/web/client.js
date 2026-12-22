'use strict';
// Test client. Draws only what the server says our sensors know.
const $ = id => document.getElementById(id);
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = a => Math.hypot(...a), norm = a => mul(a, 1 / (len(a) || 1)), mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
const rot = (q, v) => { const u = [q[1], q[2], q[3]], t = mul(cross(u, v), 2); return add(add(v, mul(t, q[0])), cross(u, t)); };
const qmix = (a, b, t) => { const s = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3] < 0 ? -1 : 1, r = a.map((v, i) => v + (b[i] * s - v) * t), l = Math.hypot(...r); return r.map(v => v / l); };
const NAME = { reactor: '반응로', capacitor: '축전기', engine: '엔진', rcs: '자세제어', tank: '추진제', radiator: '방열판', magazine: '탄약고', sensor: '센서', core: '지휘실', turret: '포탑', spinal: '주포', conduit: '배선' };
const LVL = ['', '1 탐지', '2 추적', '3 사격 해법', '4 부위 락온'];
const COL = { b: [.23, .25, .26], c: [.36, .40, .42], d: [.75, .42, .18], e: [1, .45, .12], f: [.25, .55, .95], g: [.20, .21, .24], h: [.30, .33, .36], i: [.66, .65, .60], j: [.85, .22, .06], k: [.95, .75, .15], l: [.35, .85, .75], m: [.95, .95, 1], n: [.45, .48, .50], o: [.70, .38, .22] };

let ws, design, me = -1, snaps = [], masks = {}, meshes = {}, xray = false, logs = [], flash = 0, shakes = 0;
let yaw = .5, pitch = -.25, dist = 620, W = 1, H = 1, lastLvl = 0, names = {};
const send = m => ws && ws.readyState === 1 && ws.send(m);
const S = () => snaps.length ? snaps[snaps.length - 1] : null;

// ---------------------------------------------------------------- sound
let ac; const beep = (f, d = .08, g = .04, type = 'sine', to = f) => { if (!ac) return; const o = ac.createOscillator(), v = ac.createGain(), t = ac.currentTime; o.type = type; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(to, t + d); v.gain.setValueAtTime(g, t); v.gain.exponentialRampToValueAtTime(1e-4, t + d); o.connect(v).connect(ac.destination); o.start(); o.stop(t + d); };

// -------------------------------------------------------------- network
function say(t, c = '') { logs.push({ t, c, at: performance.now() }); if (logs.length > 9) logs.shift(); }
function connect(name) {
  ws = new WebSocket(`ws://${location.host}/ws`);
  ws.onopen = () => send('join ' + name);
  ws.onclose = () => { $('big').textContent = '서버 연결이 끊겼습니다. 새로고침하면 다시 접속합니다.'; };
  ws.onmessage = e => {
    const m = JSON.parse(e.data);
    if (m.t === 's') { if (!snaps.length) look(rot(m.me.q, [1, 0, 0])); m.at = performance.now(); snaps.push(m); if (snaps.length > 12) snaps.shift(); for (const t of m.trk) if (t.n) names[t.i] = t.n; }
    else if (m.t === 'mask') { masks[m.i] = m.b; delete meshes[m.i + 'e']; delete meshes[m.i + 'x']; }
    else if (m.t === 'design') design = m;
    else if (m.t === 'hello') me = m.i;
    else if (m.t === 'e') event(m);
  };
}
function event(e) {
  const mod = e.m >= 0 && design ? NAME[design.mods[e.m].type] + ' ' + design.mods[e.m].name.split('_')[1] || '' : '', hit = e.o === me, who = names[e.o] || '표적';
  if (e.y === 'fire' && e.f === me) beep(90, .12, .05, 'square', 40);
  else if (e.y === "spinal" && e.f !== me) say("적 주포 발사", "w");
  else if (e.y === "spinal") { flash = 1; shakes = 1; beep(60, 1.4, .25, 'sawtooth', 22); say('주포 발사', 'g'); }
  else if (e.y === 'hit') { if (hit) { shakes = Math.max(shakes, e.sp ? 1 : .35); beep(140, .25, .12, 'sawtooth', 35); say(e.n ? `피격: ${e.n}칸 파괴` : '피격: 장갑이 막음', 'w'); } else { beep(900, .06, .03); say(e.n ? `${who} 명중: ${e.n}칸 파괴` : `${who} 명중: 도탄`, 'g'); } }
  else if (e.y === 'disabled') say(`${hit ? '아군' : who} ${mod} 정지`, hit ? 'w' : 'g');
  else if (e.y === 'power') say(`${hit ? '아군' : who} ${mod} 전력 끊김`, hit ? 'w' : 'g');
  else if (e.y === 'boom') { shakes = hit ? 1 : shakes; say(`${hit ? '아군' : who} 탄약고 유폭`, hit ? 'w' : 'g'); beep(50, .9, .2, 'sawtooth', 20); }
  else if (e.y === 'severed') say(`${hit ? '아군' : who} 함체 ${e.n}칸 분리`, hit ? 'w' : 'g');
  else if (e.y === 'killed') say(hit ? '지휘실 상실' : `${who} 격침`, hit ? 'w' : 'g');
}

// ---------------------------------------------------------------- WebGL
const gl = $('gl').getContext('webgl2', { antialias: true });
if (!gl) $('big').textContent = '이 브라우저는 WebGL2를 지원하지 않습니다.';
const prog = (() => {
  const c = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); return o; };
  const p = gl.createProgram();
  gl.attachShader(p, c(gl.VERTEX_SHADER, `#version 300 es
  layout(location=0) in vec3 a; layout(location=1) in vec3 n; layout(location=2) in vec3 o; layout(location=3) in vec4 c;
  uniform vec4 q; uniform vec3 pos; uniform mat3 view; uniform vec4 proj; out vec3 N, L; out vec4 C; out vec3 P;
  vec3 r(vec3 v){ vec3 t=2.*cross(q.yzw,v); return v+q.x*t+cross(q.yzw,t); }
  void main(){ L=a; C=c; N=r(n); vec3 w=r(o+a*5.)+pos; P=w; vec3 v=view*w; gl_Position=vec4(v.x*proj.x, v.y*proj.y, (v.z*(proj.w+proj.z)-2.*proj.w*proj.z)/(proj.w-proj.z), v.z); }`));
  gl.attachShader(p, c(gl.FRAGMENT_SHADER, `#version 300 es
  precision highp float; in vec3 N,L,P; in vec4 C; out vec4 f; uniform vec3 sun; uniform float glow;
  void main(){ vec3 n=normalize(N), e=normalize(-P); float d=max(dot(n,sun),0.); vec3 h=normalize(sun+e); float s=pow(max(dot(n,h),0.),24.)*.35;
  vec3 k=abs(L); vec2 g=k.x>.499?k.yz:k.y>.499?k.xz:k.xy; float ed=smoothstep(.5,.455,max(g.x,g.y));
  vec3 c=C.rgb*(.06+.95*d+.22*max(dot(n,e),0.)*vec3(.6,.8,1.)*glow)+s*d; c*=mix(.55,1.,ed); c+=C.rgb*C.a*(glow>0.?1.:.9); f=vec4(pow(c,vec3(.4545)),1.); }`));
  gl.linkProgram(p); return p;
})();
const U = n => gl.getUniformLocation(prog, n), uq = U('q'), up = U('pos'), uv = U('view'), upr = U('proj'), us = U('sun'), ug = U('glow');
const cube = gl.createBuffer(); {
  const v = []; for (let k = 0; k < 3; k++) for (const s of [-.5, .5]) for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) { const p = [0, 0, 0], n = [0, 0, 0]; p[k] = s; p[(k + 1) % 3] = a / 2; p[(k + 2) % 3] = b / 2; n[k] = s * 2; v.push(...p, ...n); }
  gl.bindBuffer(gl.ARRAY_BUFFER, cube); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW);
}
function build(id, xr, mods, sel) {
  const [nx, ny, nz] = design.n, b = masks[id], out = []; if (!b) return null;
  const live = i => parseInt(b[i >> 2], 16) >> (i & 3) & 1, was = i => design.cells[i] !== 'a';
  for (let x = 0; x < nx; x++) for (let y = 0; y < ny; y++) for (let z = 0; z < nz; z++) {
    const i = (x * ny + y) * nz + z; if (!live(i)) continue; const t = design.cells[i], o = design.owner[i];
    if (xr && 'bchi'.includes(t)) continue;                       // X-ray: machinery only
    let open = false, burnt = false;
    for (const [a, c, d] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) {
      const X = x + a, Y = y + c, Z = z + d; if (X < 0 || Y < 0 || Z < 0 || X >= nx || Y >= ny || Z >= nz) { open = true; continue; }
      const j = (X * ny + Y) * nz + Z; if (!live(j)) { open = true; if (was(j)) burnt = true; } else if (xr && 'bchi'.includes(design.cells[j])) open = true;
    }
    if (!open) continue;
    let c = COL[t] || [1, 0, 1], g = t === 'j' ? .55 : t === 'e' ? .5 : xr ? .25 : 0;
    if (burnt && !xr) { c = mix(mul(c, .35), [.9, .25, .05], .22); g = .25; }
    if (xr && mods && o >= 0) { if (mods[o][0] === 0) { c = [.35, .05, .04]; g = .3; } else if (!mods[o][1]) { c = mul(c, .25); g = 0; } }
    if (sel >= 0 && o === sel) { c = [1, 1, 1]; g = .9; }
    out.push((x + .5 - nx / 2) * 5, (y + .5 - ny / 2) * 5, (z + .5 - nz / 2) * 5, ...c, g);
  }
  const vao = gl.createVertexArray(), buf = gl.createBuffer(); gl.bindVertexArray(vao);
  gl.bindBuffer(gl.ARRAY_BUFFER, cube); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12);
  gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(out), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 3, gl.FLOAT, false, 28, 0); gl.vertexAttribDivisor(2, 1); gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 4, gl.FLOAT, false, 28, 12); gl.vertexAttribDivisor(3, 1);
  return { vao, buf, n: out.length / 7 };
}
function mesh(id, xr, mods, sel = -1) {
  const k = id + (xr ? 'x' : 'e'), sig = (xr ? JSON.stringify(mods || 0) : '') + sel; let m = meshes[k];
  if (!m || m.sig !== sig) { if (m) { gl.deleteBuffer(m.buf); gl.deleteVertexArray(m.vao); } m = build(id, xr, mods, sel); if (!m) return null; m.sig = sig; meshes[k] = m; }
  return m;
}
function draw(m, q, pos, cam, fill = .4) {
  if (!m || !m.n) return; gl.useProgram(prog); gl.bindVertexArray(m.vao);
  gl.uniform4fv(uq, q); gl.uniform3fv(up, sub(pos, cam.p)); gl.uniform3fv(us, SUN); gl.uniform1f(ug, fill);
  const { r, u, f } = cam; gl.uniformMatrix3fv(uv, false, [r[0], u[0], f[0], r[1], u[1], f[1], r[2], u[2], f[2]]); gl.uniform4f(upr, cam.fx, cam.fy, cam.near, cam.far);
  gl.drawArraysInstanced(gl.TRIANGLES, 0, 36, m.n);
}
const SUN = norm([-.45, -.6, .62]);
const camera = (p, f, w, h, fov, near, far) => { f = norm(f); const r = norm(cross(f, Math.abs(f[2]) > .995 ? [0, 1, 0] : [0, 0, 1])), u = cross(r, f), fy = 1 / Math.tan(fov / 2); return { p, f, r, u, fy, fx: fy * h / w, near, far, w, h }; };
const stars = Array.from({ length: 900 }, (_, i) => { const z = Math.random() * 2 - 1, a = Math.random() * 6.283, s = Math.sqrt(1 - z * z); return [s * Math.cos(a), s * Math.sin(a), z, Math.random() ** 3]; });

// ----------------------------------------------------------- frame state
function state() {
  const n = snaps.length; if (!n) return null; if (n === 1) return { ...snaps[0], me: snaps[0].me };
  const T = performance.now() - 100; let i = n - 2; while (i > 0 && snaps[i].at > T) i--;
  const a = snaps[i], b = snaps[i + 1], t = Math.max(0, Math.min(1.5, (T - a.at) / Math.max(1, b.at - a.at)));
  const m = { ...b.me, p: mix(a.me.p, b.me.p, t), q: qmix(a.me.q, b.me.q, Math.min(1, t)) };
  if (a.me.alive !== b.me.alive) m.p = b.me.p;
  const trk = b.trk.map(k => { const o = a.trk.find(x => x.i === k.i); return !o ? k : { ...k, b: mix(o.b, k.b, Math.min(1, t)), p: k.p && o.p ? mix(o.p, k.p, t) : k.p, q: k.q && o.q ? qmix(o.q, k.q, Math.min(1, t)) : k.q }; });
  return { me: m, trk, pr: b.pr, dt: (t - 1) * .05 };
}
const px = (d, c) => { const z = dot(d, c.f); return [(.5 + .5 * dot(d, c.r) * c.fx / z) * c.w, (.5 - .5 * dot(d, c.u) * c.fy / z) * c.h, z]; };

// ----------------------------------------------------------------- render
const o2 = $('ov').getContext('2d');
let prev = performance.now();
function frame(now) {
  requestAnimationFrame(frame); const fd = Math.min(5, ((now || prev) - prev) / 1000); prev = now || prev; flash *= Math.exp(-fd * 5); shakes *= Math.exp(-fd * 4);
  const R = Math.min(devicePixelRatio || 1, 2); W = innerWidth; H = innerHeight;
  for (const c of [$('gl'), $('ov')]) if (c.width !== Math.round(W * R) || c.height !== Math.round(H * R)) { c.width = Math.round(W * R); c.height = Math.round(H * R); }
  gl.disable(gl.SCISSOR_TEST); gl.viewport(0, 0, W * R, H * R); gl.clearColor(.012, .016, .026, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gl.disable(gl.CULL_FACE);
  o2.setTransform(R, 0, 0, R, 0, 0); o2.clearRect(0, 0, W, H); o2.font = '12px "Malgun Gothic",sans-serif'; o2.lineWidth = 1.2;
  const s = state(); if (!s || !design) return; const m = s.me;
  const f = [Math.cos(pitch) * Math.cos(yaw), Math.cos(pitch) * Math.sin(yaw), Math.sin(pitch)];
  const j = () => (Math.random() - .5) * shakes * 14;
  const up0 = norm(cross(cross(f, [0, 0, 1]), f)), cam = camera(add(add(add(m.p, mul(f, -dist)), mul(up0, dist * .16)), [j(), j(), j()]), f, W, H, 1.05, 10, 4e5);
  draw(mesh(m.i, xray, m.mods), m.q, m.p, cam);
  const tgt = s.trk.find(t => t.i === m.tgt);
  for (const t of s.trk) if (t.l >= 3 && t.p && t.q) draw(mesh(t.i, false), t.q, t.p, cam);

  // sky + plume behind markers
  for (const q of stars) { const [x, y, z] = px(q, cam); if (z > 0 && x > 0 && x < W && y > 0 && y < H && !underShip(x, y, m, cam)) { o2.fillStyle = `rgba(210,225,255,${.15 + q[3] * .8})`; o2.fillRect(x, y, 1 + q[3], 1 + q[3]); } }
  if (m.thr > .01) design.mods.forEach((d, i) => { if (d.type !== 'engine' || !m.mods[i][0] || !m.mods[i][1]) return; const a = px(sub(add(m.p, rot(m.q, [-150, d.c[1], d.c[2]])), cam.p), cam), L = 60 + 240 * m.thr, b = px(sub(add(m.p, rot(m.q, [-150 - L, d.c[1], d.c[2]])), cam.p), cam); if (a[2] < 10 || b[2] < 10) return; const w = 8 * cam.fy * H / 2 / a[2], g = o2.createLinearGradient(a[0], a[1], b[0], b[1]); g.addColorStop(0, `rgba(190,225,255,${.9 * m.thr})`); g.addColorStop(.25, `rgba(90,150,255,${.5 * m.thr})`); g.addColorStop(1, 'rgba(60,90,255,0)'); o2.strokeStyle = g; o2.lineWidth = w; o2.lineCap = 'round'; o2.beginPath(); o2.moveTo(a[0], a[1]); o2.lineTo(b[0], b[1]); o2.stroke(); o2.lineCap = 'butt'; });
  o2.lineWidth = 1.2;
  for (const p of s.pr) { const v = [p[4], p[5], p[6]], a0 = add([p[1], p[2], p[3]], mul(v, s.dt)), a = px(sub(a0, cam.p), cam), b = px(sub(sub(a0, mul(sub(v, m.v), .02)), cam.p), cam); if (a[2] < 5 || b[2] < 5) continue; o2.strokeStyle = p[7] ? (p[8] ? '#fff' : '#ffc37a') : '#ff5a48'; o2.lineWidth = p[8] ? 4 : 2; o2.beginPath(); o2.moveTo(a[0], a[1]); o2.lineTo(b[0], b[1]); o2.lineTo(a[0] + 1, a[1] + 1); o2.stroke(); }
  o2.lineWidth = 1.2;
  hud(s, m, tgt, cam); scope(s, m); zoomView(m, tgt, R);
  if (flash > .02) { o2.fillStyle = `rgba(255,240,220,${flash * .8})`; o2.fillRect(0, 0, W, H); }
}
function underShip(x, y, m, cam) {                                // stars are drawn on the overlay: keep them off the hull
  const a = px(sub(add(m.p, rot(m.q, [150, 0, 0])), cam.p), cam), b = px(sub(add(m.p, rot(m.q, [-150, 0, 0])), cam.p), cam); if (a[2] < 1 || b[2] < 1) return false;
  const dx = b[0] - a[0], dy = b[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1)));
  return Math.hypot(x - a[0] - dx * t, y - a[1] - dy * t) < 38 * cam.fy * H / 2 / (a[2] + (b[2] - a[2]) * t);
}
const mark = (x, y, r, k) => { o2.beginPath(); if (k === 'o') o2.arc(x, y, r, 0, 7); else if (k === '+') { o2.moveTo(x - r, y); o2.lineTo(x - r / 3, y); o2.moveTo(x + r / 3, y); o2.lineTo(x + r, y); o2.moveTo(x, y - r); o2.lineTo(x, y - r / 3); o2.moveTo(x, y + r / 3); o2.lineTo(x, y + r); } else { for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { o2.moveTo(x + a * r, y + b * r * .45); o2.lineTo(x + a * r, y + b * r); o2.lineTo(x + a * r * .45, y + b * r); } } o2.stroke(); };
const km = d => d >= 1e4 ? (d / 1000).toFixed(1) + ' km' : d.toFixed(0) + ' m';
function hud(s, m, tgt, cam) {
  const bow = rot(m.q, [1, 0, 0]); let b = px(bow, cam);
  if (b[2] > 0) { o2.strokeStyle = '#cfe0e8'; mark(b[0], b[1], 13, '+'); }
  const zl = W - Math.min(W * .34, 460) - 30;
  for (const t of s.trk) {
    const d = t.p ? sub(t.p, cam.p) : t.b; let [x, y, z] = px(d, cam); const sel = t.i === m.tgt, dead = t.alive === 0;
    o2.strokeStyle = o2.fillStyle = dead ? '#5b7482' : sel ? '#ff9a4a' : '#8fd3e8';
    if (z <= 0 || x < 24 || y < 24 || x > zl || y > H - 24) { let a = Math.atan2((y - H / 2) * (z > 0 ? 1 : -1), (x - W / 2) * (z > 0 ? 1 : -1)); x = W / 2 + Math.cos(a) * Math.min(W, H) * .33; y = H / 2 + Math.sin(a) * Math.min(W, H) * .33; o2.save(); o2.translate(x, y); o2.rotate(a); o2.beginPath(); o2.moveTo(12, 0); o2.lineTo(-5, 7); o2.lineTo(-5, -7); o2.closePath(); o2.fill(); o2.restore(); o2.fillText(t.p ? km(len(sub(t.p, m.p))) : '방향만', x + 14, y + 4); continue; }
    if (t.l === 1) { o2.setLineDash([4, 5]); mark(x, y, 20, 'o'); o2.setLineDash([]); o2.fillText('미상 신호', x + 26, y + 4); continue; }
    mark(x, y, 15, '['); const D = len(sub(t.p, m.p)), cl = -dot(sub(t.v, m.v), norm(sub(t.p, m.p)));
    if (sel && t.l < 4) { o2.globalAlpha = .7; mark(x, y, 18 + 70 * (1 - t.sol), 'o'); o2.globalAlpha = 1; }
    o2.fillText(`${dead ? '잔해 ' : ''}${t.n || '접촉 ' + t.i}`, x + 22, y - 5); o2.fillText(`${km(D)}  ${cl >= 0 ? '접근' : '이탈'} ${Math.abs(cl).toFixed(0)} m/s`, x + 22, y + 11);
  }
  if (tgt && tgt.v) { const rv = sub(m.v, tgt.v); if (len(rv) > 5) { const p = px(norm(rv), cam); if (p[2] > 0) { o2.strokeStyle = '#7fe0a0'; mark(p[0], p[1], 6, 'o'); o2.beginPath(); o2.moveTo(p[0] - 12, p[1]); o2.lineTo(p[0] - 6, p[1]); o2.moveTo(p[0] + 6, p[1]); o2.lineTo(p[0] + 12, p[1]); o2.stroke(); } } }
  if (m.lead) { const p = px(m.lead, cam), D = tgt && tgt.p ? len(sub(tgt.p, m.p)) : 1, ok = m.gerr >= 0 && m.gerr * D < 20; if (p[2] > 0) { o2.strokeStyle = o2.fillStyle = ok ? '#7fff9a' : '#ff9a4a'; mark(p[0], p[1], 9, 'o'); mark(p[0], p[1], 3, 'o'); o2.fillText(ok ? '주포 정렬됨' : `주포 오차 ${(m.gerr * 57.3).toFixed(2)}°`, p[0] + 22, p[1] + 30); } }
}
function scope(s, m) {
  const x0 = 162, y0 = 130, R = 108; o2.fillStyle = '#070b10d0'; o2.beginPath(); o2.arc(x0, y0, R + 8, 0, 7); o2.fill(); o2.strokeStyle = '#24343f';
  const r = d => R * Math.min(1, Math.log10(1 + d / 1000) / Math.log10(301)); o2.fillStyle = '#5b7482';
  for (const d of [10, 50, 300]) { o2.beginPath(); o2.arc(x0, y0, r(d * 1000), 0, 7); o2.stroke(); o2.fillText(d, x0 + 3, y0 - r(d * 1000) + 12); }
  if (m.radar && m.dark <= 0) { const a = performance.now() / 900 % 6.283; o2.strokeStyle = '#3f7f95'; o2.beginPath(); o2.moveTo(x0, y0); o2.lineTo(x0 + Math.cos(a) * R, y0 + Math.sin(a) * R); o2.stroke(); }
  const cy = Math.cos(yaw), sy = Math.sin(yaw), to = d => [-(-d[0] * sy + d[1] * cy), -(d[0] * cy + d[1] * sy)];
  const b = to(rot(m.q, [1, 0, 0])); o2.strokeStyle = '#cfe0e8'; o2.beginPath(); o2.moveTo(x0, y0); o2.lineTo(x0 + b[0] * 20, y0 + b[1] * 20); o2.stroke();
  for (const t of s.trk) { o2.strokeStyle = o2.fillStyle = t.i === m.tgt ? '#ff9a4a' : '#8fd3e8';
    if (t.l === 1) { const q = norm([...to(t.b), 0]); o2.setLineDash([3, 4]); o2.beginPath(); o2.moveTo(x0 + q[0] * 24, y0 + q[1] * 24); o2.lineTo(x0 + q[0] * R, y0 + q[1] * R); o2.stroke(); o2.setLineDash([]); }
    else { const d = sub(t.p, m.p), l = len(d), q = mul(to(d), 1), h = Math.hypot(q[0], q[1]) || 1, rr = r(l), X = x0 + q[0] / l * rr, Y = y0 + q[1] / l * rr, Z = d[2] / l * rr; o2.beginPath(); o2.moveTo(X, Y); o2.lineTo(X, Y - Z); o2.stroke(); o2.fillRect(X - 3, Y - Z - 3, 6, 6); } }
}
function zoomView(m, t, R) {
  const w = Math.min(W * .34, 460), x = W - 12 - w, y = 12 + 29, h = w - 2; const P = m.part;
  gl.enable(gl.SCISSOR_TEST); gl.scissor((x + 1) * R, (H - y - h) * R, (w - 2) * R, h * R); gl.viewport((x + 1) * R, (H - y - h) * R, (w - 2) * R, h * R); gl.clearColor(.02, .03, .042, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  o2.clearRect(x, y, w, h);
  if (t && t.l >= 3 && t.q) { const d = sub(t.p, m.p), c = camera(mul(norm(d), -1500), d, w, h, .205, 500, 3000); draw(mesh(t.i, xray && t.l >= 4, t.mods, t.l >= 4 ? P : -1), t.q, [0, 0, 0], c, 1.6); }
  else { o2.fillStyle = '#5b7482'; for (let i = 0; i < 260; i++) o2.fillRect(x + Math.random() * w, y + Math.random() * h, 2, 1); o2.textAlign = 'center'; o2.fillStyle = '#93a9b5'; o2.fillText(!t ? 'T로 표적을 지정하세요' : t.l === 1 ? '방향만 확인됨. 레이더(R)로 거리를 재세요' : '영상 확보 중', x + w / 2, y + h / 2); o2.textAlign = 'left'; }
  gl.disable(gl.SCISSOR_TEST);
}

// ------------------------------------------------------------------ panels
const look = d => { d = norm(d); yaw = Math.atan2(d[1], d[0]); pitch = Math.asin(Math.max(-1, Math.min(1, d[2]))); };
const BTN = [['target', '표적 전환', 'T'], ['look', '표적 보기', 'C'], ['radar', '레이더', 'R'], ['aim', '함수를 시선으로', 'F'], ['match', '상대속도 맞춤', 'V'], ['free', '포탑 사격', 'G'], ['gun', '주포 정렬', 'B'], ['spinal', '주포 발사', 'Space'], ['xray', '투시', 'X'], ['down', '추력 −', 'S'], ['up', '추력 +', 'W']];
for (const [id, t, k] of BTN) { const b = document.createElement('button'); b.id = 'b_' + id; b.append(t); const q = document.createElement('kbd'); q.textContent = k; b.append(q); b.onclick = () => { act(id); b.blur(); }; $('ctl').append(b); }
let want = 0;
function act(a) {
  const s = S(); if (!s) return; const m = s.me;
  if (!m.alive) { if (m.dead > 5) { send('respawn'); want = 0; } return; }
  if (a === 'target') { const L = s.trk.filter(t => t.alive !== 0).map(t => t.i).sort((x, y) => x - y); if (L.length) send('target ' + L[(L.indexOf(m.tgt) + 1) % L.length]); else say('탐지된 표적이 없습니다'); }
  else if (a === 'look') { const t = s.trk.find(k => k.i === m.tgt) || s.trk[0]; if (t) look(t.p ? sub(t.p, m.p) : t.b); }
  else if (a === 'radar') { send('radar ' + (m.radar ? 0 : 1)); say(m.radar ? '레이더 끔: 수동 탐지' : '레이더 켬: 내 방향이 노출됩니다'); }
  else if (a === 'aim') send(`aim ${Math.cos(pitch) * Math.cos(yaw)} ${Math.cos(pitch) * Math.sin(yaw)} ${Math.sin(pitch)}`);
  else if (a === 'match' || a === 'free' || a === 'gun') send(`${a} ${m[a] ? 0 : 1}`);
  else if (a === 'spinal') { if (m.dark > 0) return say('정전 중', 'w'); if (m.e < .2) return say('축전기 충전 부족', 'w'); send('spinal'); beep(80, 3, .1, 'sawtooth', 900); }
  else if (a === 'xray') xray = !xray;
  else if (a === 'up' || a === 'down') { want = Math.max(0, Math.min(1, Math.round((want + (a === 'up' ? .1 : -.1)) * 10) / 10)); send('thr ' + want); }
}
const KEY = { KeyT: 'target', KeyR: 'radar', KeyF: 'aim', KeyC: 'look', KeyV: 'match', KeyG: 'free', KeyB: 'gun', Space: 'spinal', KeyX: 'xray', KeyS: 'down', KeyW: 'up' };
addEventListener('keydown', e => { if ($('join') || e.ctrlKey || e.metaKey) return; const a = KEY[e.code]; if (!a || (e.repeat && a !== 'up' && a !== 'down')) return; e.preventDefault(); act(a); });
let drag = null; $('gl').onpointerdown = e => { drag = [e.clientX, e.clientY]; $('gl').setPointerCapture(e.pointerId); };
$('gl').onpointermove = e => { if (!drag) return; yaw -= (e.clientX - drag[0]) * .004; pitch = Math.max(-1.5, Math.min(1.5, pitch - (e.clientY - drag[1]) * .004)); drag = [e.clientX, e.clientY]; };
$('gl').onpointerup = $('gl').onpointercancel = () => drag = null; $('gl').onwheel = e => { dist = Math.max(180, Math.min(4000, dist * Math.exp(e.deltaY * .001))); };
$('join').onsubmit = e => { e.preventDefault(); ac = new (window.AudioContext || window.webkitAudioContext)(); connect($('nm').value.trim() || '함장'); $('join').remove(); };

const bar = (n, v, t, c = '') => `<div class="bar"><span>${n}</span><i><b style="width:${Math.max(0, Math.min(1, v)) * 100}%;${c && 'background:' + c}"></b></i><span>${t}</span></div>`;
let partSig = '';
setInterval(() => {
  const s = S(); if (!s || !design) return; const m = s.me, t = s.trk.find(k => k.i === m.tgt), now = performance.now();
  const tot = m.mods.reduce((a, x) => a + x[0], 0) / m.mods.length, ws = m.mods.reduce((a, x, i) => a + (design.mods[i].type === 'sensor' ? x[0] * x[1] / 2 : 0), 0);
  $('bars').innerHTML = bar('축전기', m.e, Math.round(m.e * 100) + '%', m.dark > 0 ? '#ff5a48' : '#4f9dff') + bar('추력', m.thr, m.g.toFixed(2) + ' g', '#cfe0e8') + bar('센서', ws, Math.round(ws * 100) + '%') + bar('함체', tot, Math.round(tot * 100) + '%', tot < .5 ? '#ff5a48' : '#7fc89a') + `<div class="bar"><span>탄약</span><span>${m.ammo}발</span><span>격침 ${m.kills}</span></div>`;
  $('tur').innerHTML = m.tur.map((u, i) => { const x = m.mods[u[0]], st = !x[0] ? ['파괴', '#ff5a48'] : !x[1] ? ['정전', '#ff5a48'] : m.dark > 0 || m.spool > 0 ? ['차단', '#5b7482'] : u[3] < 1 ? [Math.round(u[3] * 100) + '%', '#4f9dff'] : !t || t.l < 3 ? ['대기', '#5b7482'] : !u[4] ? ['사각', '#ff9a4a'] : u[6] ? ['가림', '#ff9a4a'] : u[5] ? ['조준', '#7fff9a'] : ['선회', '#cfe0e8']; return `<div>${i + 1}<br><span style="color:${st[1]}">${st[0]}</span></div>`; }).join('');
  for (const k of ['radar', 'free', 'match', 'gun']) $('b_' + k).classList.toggle('on', !!m[k]); $('b_xray').classList.toggle('on', xray); $('b_spinal').classList.toggle('hot', m.e > .8 && m.dark <= 0);
  $('zname').textContent = t ? (t.n || '접촉 ' + t.i) : '표적 확대'; $('zlvl').textContent = t ? '락온 ' + LVL[t.l] : ''; $('zlvl').style.color = t && t.l >= 3 ? '#ff9a4a' : '#8fd3e8';
  $('zinfo').innerHTML = !t ? '표적 없음' : t.l < 2 ? '거리 미상' : `거리 ${km(len(sub(t.p, m.p)))} · 위치 오차 ${t.s.toFixed(0)} m<br>사격 해법 ${Math.round(t.sol * 100)}% · 부위 락온 ${Math.round(t.pq * 100)}%`;
  const lvl = t ? t.l : 0; if (lvl > lastLvl) beep(300 + lvl * 220, .14, .06); else if (lvl < lastLvl) beep(260, .2, .05, 'square', 140); lastLvl = lvl;
  const sig = t && t.l >= 4 ? m.part + JSON.stringify(t.mods) : ''; $('parts').style.display = sig ? 'block' : 'none';
  if (sig !== partSig) { partSig = sig; $('plist').innerHTML = ''; if (sig) design.mods.forEach((d, i) => { if (!['reactor', 'capacitor', 'engine', 'magazine', 'sensor', 'core', 'turret'].includes(d.type)) return; const b = document.createElement('button'); b.textContent = `${NAME[d.type]} ${d.name.split('_')[1] || ''}`; b.disabled = !t.mods[i][0]; b.className = m.part === i ? 'on' : ''; b.onclick = () => { send('part ' + (m.part === i ? -1 : i)); b.blur(); }; $('plist').append(b); }); }
  $('log').innerHTML = logs.filter(l => now - l.at < 9000).map(l => `<div class="${l.c}"></div>`).join(''); [...$('log').children].forEach((d, i) => d.textContent = logs.filter(l => now - l.at < 9000)[i].t);
  $('big').textContent = !m.alive ? (m.dead > 5 ? '함선 상실. 아무 조작 버튼이나 누르면 재출격합니다' : '함선 상실') : m.spool > 0 ? `주포 충전 ${m.spool.toFixed(1)}` : m.dark > 0 ? `정전 ${m.dark.toFixed(1)}` : '';
}, 100);
requestAnimationFrame(frame);
