uniform sampler2D tex_a : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D tex_n : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D tex_l : filter_linear;
uniform vec3 scale = vec3(1.0);
uniform bool baked = true;
global uniform vec4 in_white;     // rgb colour, a level
global uniform vec4 in_red;
global uniform vec4 in_glow;
global uniform vec4 in_core;
uniform float core_room = 0.0;
global uniform float in_hurt;     // 0 whole .. 1 a wreck
uniform bool holed = false;
uniform vec4 hole[10];            // centre and size of what is torn open, and from which damage on
uniform float hole_at[10];
varying vec3 lp; varying vec3 ln; varying flat float mid;
const vec4 C[18] = {vec4(.40,.40,.38,.46), vec4(.125,.137,.147,.5), vec4(.05,.055,.061,.55), vec4(.078,.081,.085,.36), vec4(.46,.46,.47,.30), vec4(.12,.122,.128,.40), vec4(.62,.30,.15,.28), vec4(.022,.022,.024,.7), vec4(.55,.15,.03,.45), vec4(.52,.31,.04,.5),
	vec4(1.,1.,1.,.5), vec4(1.,.05,.02,.5), vec4(.2,.8,1.,.5), vec4(1.,1.,1.,.5), vec4(.05,.052,.056,.5), vec4(.095,.047,.026,.55), vec4(.36,.35,.32,.75), vec4(.012,.012,.014,.06)};
const float M[18] = {0.,0.,0.,.25, 1.,1.,1.,0., 0.,0.,0.,0., 0.,0.,.6,0., 0.,.3};

void vertex() { lp = VERTEX; ln = NORMAL; mid = floor(COLOR.a * 32.0); }
#ifdef LITE                                                // tablets: the side that faces most, one picture instead of three blended
vec4 tri(sampler2D t, vec3 p, vec3 w) { vec3 x = dFdx(p), y = dFdy(p); return w.x > w.y && w.x > w.z ? textureGrad(t, p.zy, x.zy, y.zy) : w.y > w.z ? textureGrad(t, p.xz, x.xz, y.xz) : textureGrad(t, p.xy, x.xy, y.xy); }
#else
vec4 tri(sampler2D t, vec3 p, vec3 w) {                    // most faces look one way: what would count for less than half a hundredth is not read at all
	vec3 x = dFdx(p), y = dFdy(p); vec4 c = vec4(0.0); w *= step(.005, w); w /= w.x + w.y + w.z;
	if (w.x > 0.0) c += textureGrad(t, p.zy, x.zy, y.zy) * w.x;
	if (w.y > 0.0) c += textureGrad(t, p.xz, x.xz, y.xz) * w.y;
	if (w.z > 0.0) c += textureGrad(t, p.xy, x.xy, y.xy) * w.z;
	return c;
}
#endif
float noise(vec2 p) { return texture(tex_a, p).r; }
float soft(vec2 p, float l) { return textureLod(tex_a, p, l).r; }

void fragment() {
	int id = clamp(int(mid + .1), 0, 17); vec4 c = C[id]; float burn = 0.0, hot = 0.0, big = 0.0;
#ifndef WHOLE                                              // a shader that may cut holes cannot be sorted by depth beforehand
	if (in_hurt > .02) {
		big = noise(lp.xz * .043 + lp.y * .031) * .65 + noise(lp.zy * .13 + lp.x * .11) * .35;
		if (holed) for (int i = 0; i < 10; i++) {
			float open = smoothstep(hole_at[i], hole_at[i] + .14, in_hurt); if (open <= 0.0) continue;
			vec3 v = lp - hole[i].xyz; float l = length(v), R = hole[i].w * (.45 + .55 * open); if (l > R * 2.6) continue;
			vec3 e = v / max(l, .01); float a = l + (soft(e.xy * .23 + e.z * .19 + float(i) * .31, 5.0) - .5) * R * 1.5 + (soft(lp.zx * .16 + lp.y * .13, 3.0) - .5) * R * .55;
			if (a < R) discard;
			hot = max(hot, smoothstep(R + .11, R, a)); burn = max(burn, smoothstep(R * 2.1, R * 1.05, a));
		}
	}
#endif
	vec3 n = normalize(ln), w = pow(abs(n), vec3(6.0)); w /= w.x + w.y + w.z;
	vec3 tp = lp / 2.6 + COLOR.b * .61; vec4 a = tri(tex_a, tp, w), f = tri(tex_a, tp * 4.7, w);
	vec3 col = c.rgb * (1.0 + (COLOR.b - .5) * (id < 4 ? .36 : .12)); float rough = c.a + (a.w - .5) * .34 + (f.g - .5) * .12, metal = M[id];
	bool paint = id < 4 || id == 8 || id == 9;
	if (id == 9) col = mix(col, vec3(.022), step(.5, fract((lp.x + lp.y + lp.z) / .22)));
	if (paint) {
		col = mix(col, vec3(.05, .045, .04), smoothstep(.5, .82, a.r) * .32);                                     // grime
		float e = clamp(COLOR.g * smoothstep(.42, .56, f.g) + smoothstep(.735, .77, f.g * .6 + a.g * .4) * .7, 0.0, 1.0); col = mix(col, vec3(.34, .33, .32), e * .7); metal = mix(metal, .9, e); rough -= e * .14;      // worn edges
	}
	if (id < 2) {                                                                                                // fine seams and fasteners
		vec4 h = tri(tex_n, lp / 2.1 + COLOR.b * 3.1, w); vec2 nx = h.xy * 2.0 - 1.0; vec3 t1 = normalize(abs(n.y) > .8 ? cross(n, vec3(1, 0, 0)) : cross(n, vec3(0, 1, 0))), t2 = cross(n, t1);
		n = normalize(n + (t2 * nx.x + t1 * nx.y) * .4); col *= mix(.55, 1.0, h.z);
	}
	if (id == 3 && abs(ln.y) > .8) {                                                                              // tread plate, polished where people walk
		vec2 u = lp.xz * 14.0; vec2 k = floor(u); u = fract(u) - .5; if (mod(k.x + k.y, 2.0) < 1.0) u = u.yx; float b = smoothstep(.20, .10, length(u * vec2(.42, 1.7))); float fade = 1.0 - smoothstep(.02, .08, length(fwidth(lp)));
		n = normalize(n + vec3(u.x * .5, 0.0, u.y * 1.6) * b * (1.0 - b) * 3.0 * fade); col = mix(col, vec3(.2), b * .5 * fade); rough = mix(rough, .26, b * .6 * fade);
	}
	if (id == 14) {                                                                                               // grating
		vec2 u = (w.y > .5 ? lp.xz : w.x > .5 ? lp.zy : lp.xy); float fw = length(fwidth(u)), h = smoothstep(.36, .30, abs(fract(u.x / .045) - .5)) * smoothstep(.42, .37, abs(fract(u.y / .16) - .5)); h = mix(h, .55, smoothstep(.012, .045, fw));
		col = mix(col * 2.6, vec3(.004), h); rough = mix(.42, 1.0, h); metal *= 1.0 - h;
	}
	if (id == 16) col *= .8 + .4 * a.r;
	if (in_hurt > .02 && id != 10 && id != 11 && id != 13) {                                                      // soot, burnt paint, bare scraped metal
		float s = max(smoothstep(.70 - in_hurt * .34, .84 - in_hurt * .30, big + (f.g - .5) * .22), burn); float scar = smoothstep(.80 - in_hurt * .16, .83 - in_hurt * .16, a.g * .6 + f.r * .4) * in_hurt;
		col = mix(col, vec3(.24, .22, .20), scar * .8); metal = mix(metal, .9, scar * .8); col = mix(col, vec3(.010, .009, .008), s * .88); metal *= 1.0 - s * .8; rough = mix(rough, .95, s * .8);
	}
	float ao = COLOR.r; vec3 light; vec3 gc = mix(in_glow.rgb, in_core.rgb, core_room); float gl = mix(in_glow.a, in_core.a, core_room);
	if (baked) { vec3 l = texture(tex_l, UV).rgb; l *= l * scale; light = l.r * in_white.rgb * in_white.a + l.g * in_red.rgb * in_red.a + l.b * gc * gl; }
	else light = (in_white.rgb * in_white.a * .5 + in_red.rgb * in_red.a * .25 + gc * gl * .22) * (.4 + .6 * ao);
	if (in_hurt > .02) light *= 1.0 - in_hurt * (.35 + .5 * smoothstep(.42, .58, noise(lp.xz * .021 + .37)));      // with the lamps gone, whole corners go dark
	light += vec3(.010, .013, .018);
	vec3 em = light * col * mix(1.0, .42, metal);
	if (id == 10) {
		float own = fract(COLOR.b * 91.7 + floor(lp.x * .4) * .37 + floor(lp.z * .4) * .23), k = in_hurt * 1.05 - own, fl = step(.45, fract(sin(floor(TIME * 17.0) + own * 90.0) * 4375.5));
		em = in_white.rgb * (in_white.a * 1.5 * (k > .12 ? .012 : k > 0.0 ? fl * .8 : 1.0) + .02);
	}
	if (id == 11) em = in_red.rgb * (in_red.a * 3.4) + vec3(.03, .004, .002);
	if (id == 12) { float r = fract(COLOR.b * 47.0), blink = r < .3 ? step(.5, fract(TIME * (.4 + r * 3.0) + r * 9.0)) * .8 + .2 : 1.0; vec3 k = r < .62 ? vec3(.12, .75, 1.0) : r < .84 ? vec3(1.0, .5, .12) : vec3(.3, 1.0, .5); if (core_room > .5 || !baked) { k = in_core.rgb; blink = 1.0; } em = k * blink * 1.9 * max(gl, .03); }
	if (id == 13) {                                                                                               // plasma column
		float an = atan(lp.z, lp.x + 54.0) / TAU; float t = TIME * (.25 + in_core.a * .3); float q = noise(vec2(an * 2.0 + t * .06, lp.y * .06 - t * .5)) * .6 + noise(vec2(an * 3.0 - t * .11, lp.y * .17 - t * .9)) * .4;
		float rim = pow(clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0), .8); em = (in_core.rgb * smoothstep(.3, .75, q) * 5.0 + vec3(1.0) * smoothstep(.56, .8, q) * 7.0 + in_core.rgb * .9) * (.25 + rim) * in_core.a;
	}
#ifdef LITE
	if (id == 10 || id == 11) em *= min(1.0, 1.5 / max(max(em.r, em.g), max(em.b, 1e-3)));           // far brighter than white, a half covered point is still white and every edge is a saw
#endif
	em += vec3(1.0, .30, .05) * hot * hot * (.7 + .35 * sin(TIME * 2.3 + lp.x * 3.0 + lp.z * 2.0)) * step(.001, hot);
	if (id >= 10 && id <= 13) { col = vec3(0.0); metal = 0.0; rough = .6; }
	if (!FRONT_FACING) n = -n;
	ALBEDO = col; METALLIC = metal; ROUGHNESS = clamp(rough, .05, 1.0); EMISSION = em; AO = mix(.35, 1.0, ao); AO_LIGHT_AFFECT = .2; SPECULAR = .5;
	NORMAL = normalize((VIEW_MATRIX * vec4(MODEL_NORMAL_MATRIX * n, 0.0)).xyz);
}
