shader_type spatial;
// The harbour's skin: plates, seams, soot and lit windows, worked out from the position on the hull.
render_mode cull_back;
uniform vec3 base : source_color = vec3(.42, .43, .44); uniform float rough = .62; uniform float metal = .55; uniform float windows = 0.; uniform vec3 glow : source_color = vec3(0.); uniform float cells = 0.;
varying vec3 p; varying vec3 n;
float h(vec3 q) { q = fract(q * .1031); q += dot(q, q.zyx + 31.32); return fract((q.x + q.y) * q.z); }
float vn(vec3 q) { vec3 i = floor(q), f = fract(q); f = f * f * (3. - 2. * f); return mix(mix(mix(h(i), h(i + vec3(1, 0, 0)), f.x), mix(h(i + vec3(0, 1, 0)), h(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h(i + vec3(0, 0, 1)), h(i + vec3(1, 0, 1)), f.x), mix(h(i + vec3(0, 1, 1)), h(i + vec3(1)), f.x), f.y), f.z); }
void vertex() { p = VERTEX; n = NORMAL; }
void fragment() {
	vec3 a = abs(n); float r = length(p.xz); float ang = atan(p.z, p.x); vec2 uv; if (a.y > .7) uv = r > 200. ? vec2(ang * 1500., r) : p.xz; else if (r > 200. && dot(normalize(p.xz), n.xz) * dot(normalize(p.xz), n.xz) > .5) uv = vec2(ang * max(300., floor(r / 300.) * 300.), p.y); else uv = vec2(p.x + p.z, p.y);
	float px = length(fwidth(uv)); vec2 g = uv / vec2(46., 23.); g.x += .5 * mod(floor(g.y), 2.); vec2 id = floor(g), f = fract(g); float s = h(vec3(id, 7.)), fade = smoothstep(14., 3., px); vec2 e = min(f, 1. - f) * vec2(46., 23.); float seam = smoothstep(1.4, .4, min(e.x, e.y)) * fade;
	float dirt = vn(p * .006) * .6 + vn(p * .03) * .4; ALBEDO = base * (.72 + .30 * mix(.5, s, fade) + .35 * (dirt - .5)) * (1. - .55 * seam); ROUGHNESS = clamp(rough + (s - .5) * .18 * fade, .2, 1.); METALLIC = metal; vec3 o = glow;
	if (windows > 0.) { vec2 w = uv / vec2(9., 13.), wi = floor(w), wf = fract(w); float on = step(1. - windows, h(vec3(wi, 3.))) * step(.45, h(vec3(floor(wi / vec2(9., 2.)), 5.))); float m = smoothstep(.18, .28, wf.x) * smoothstep(.82, .72, wf.x) * smoothstep(.30, .38, wf.y) * smoothstep(.70, .62, wf.y); float k = smoothstep(7., 2., px); o += mix(vec3(1., .78, .48), vec3(.7, .85, 1.), step(.8, h(vec3(wi, 9.)))) * on * mix(.16, m, k) * 2.2; }
	if (cells > 0.) { vec2 c = abs(fract(uv / 40.) - .5); ALBEDO = mix(ALBEDO, vec3(.10, .035, .02), smoothstep(.5, .46, max(c.x, c.y))); }
	EMISSION = o;
}
