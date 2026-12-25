// One material for the whole fleet. COLOR: r occlusion, g bevel, b random per plate, a material id.
uniform sampler2D tex_a : repeat_enable, filter_linear_mipmap_anisotropic;   // blotch, chips, streaks, grain
uniform sampler2D tex_n : repeat_enable, filter_linear_mipmap_anisotropic;   // panel lines: normal xy, height
uniform sampler3D dmg : filter_linear, repeat_disable;                       // r alive, g heat
uniform vec3 grid = vec3(60.0, 29.0, 29.0);
uniform float tile = 24.0;
uniform float panel = 1.0;
instance uniform vec3 livery = vec3(.56, .125, .026);   // squadron colour, replaces the orange paint
instance uniform float wreck = 0.0;
instance uniform float drive = 0.0;
instance uniform float heat = 0.0;
instance uniform float charge = 0.0;    // spinal seam
instance uniform float coil = 0.0;      // inertia store
instance uniform float field = 0.0;     // warp ring
uniform float cell = 5.0;
uniform vec4 radx = vec4(1e9);         // radiator rings of the big ship
uniform vec4 coilx = vec4(1e9);
uniform float ringx = 1e9;
uniform sampler2D tex_mark : filter_linear_mipmap_anisotropic; uniform vec3 mark = vec3(0.);      // the number on the side: where, how long
uniform vec4 hits[6]; uniform float hitr[6]; uniform int hitn = 0;          // fresh marks on the armour: where, how hot, how wide
varying vec3 lp;
varying vec3 ln;
varying flat float mid;
#ifdef LITE
varying flat vec4 vc; varying flat vec4 vq;
#endif

// colour, roughness | metal, wear, emission, tint variation
const vec4 C[28] = {vec4(.200,.222,.230,.52), vec4(.085,.097,.105,.55), vec4(.56,.125,.026,.50), vec4(.034,.037,.041,.62), vec4(.62,.61,.57,.5),
	vec4(.36,.36,.37,.34), vec4(.105,.108,.116,.42), vec4(.60,.27,.13,.30), vec4(.022,.022,.024,.65), vec4(.62,.36,.03,.55), vec4(1.,.62,.28,.5), vec4(1.,.04,.015,.5),
	vec4(.03,.012,.05,.06), vec4(1.,.13,.018,.6), vec4(.85,.075,.012,.6), vec4(.42,.03,.01,.6), vec4(.35,.62,1.,.5), vec4(.46,.45,.42,.48),
	vec4(.072,.079,.088,.46), vec4(.040,.044,.050,.52), vec4(.032,.034,.039,.6), vec4(.24,.24,.25,.38), vec4(.07,.073,.078,.45), vec4(.50,.22,.10,.36), vec4(1.,.30,.06,.5), vec4(1.,.17,.025,.5), vec4(1.,.70,.42,.5), vec4(.5,.5,.48,.5)};
const vec4 P[28] = {vec4(0.,1.,0.,.30), vec4(0.,1.,0.,.25), vec4(0.,1.,0.,.12), vec4(.2,.4,0.,.2), vec4(0.,1.,0.,.05),
	vec4(1.,.3,0.,.2), vec4(1.,.4,0.,.2), vec4(1.,.3,0.,.2), vec4(0.,0.,0.,.2), vec4(0.,1.,0.,0.), vec4(0.,0.,9.,0.), vec4(0.,0.,6.,0.),
	vec4(.6,0.,0.,0.), vec4(0.,0.,2.6,.2), vec4(0.,0.,1.5,.2), vec4(0.,0.,.7,.2), vec4(0.,0.,14.,0.), vec4(0.,.6,0.,.06),
	vec4(.2,1.,0.,.28), vec4(.2,.9,0.,.28), vec4(.2,.4,0.,.3), vec4(1.,.3,0.,.2), vec4(1.,.4,0.,.2), vec4(1.,.3,0.,.2), vec4(0.,0.,1.6,0.), vec4(0.,0.,1.5,0.), vec4(0.,0.,7.,0.), vec4(0.,.6,0.,.06)};

void vertex() {
	lp = VERTEX; ln = NORMAL; mid = floor(COLOR.a * 32.0);
#ifdef LITE
	vc = C[clamp(int(mid + .1), 0, 27)]; vq = P[clamp(int(mid + .1), 0, 27)];
#endif
}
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

float hh(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float band(vec4 c, float x) { vec4 d = smoothstep(vec4(95.0), vec4(55.0), abs(c - x)); return max(max(d.x, d.y), max(d.z, d.w)); }

void fragment() {
	int id = clamp(int(mid + .1), 0, 27);
#ifdef LITE
	vec4 c = vc, q = vq;
#else
	vec4 c = C[id], q = P[id];
#endif
	vec3 n = normalize(ln), w = pow(abs(n), vec3(6.0)); w /= w.x + w.y + w.z;
	vec3 tp = lp / tile + COLOR.b * .37; vec4 a = tri(tex_a, tp, w); float px0 = length(fwidth(lp));
	float hot = 0.0, scorch = 0.0, grow = 0.0; float cs = cell / 5.0;
#ifdef DAMAGE
	{
		vec3 g = vec3(lp.x, -lp.z, lp.y);                     // back to simulation axes
#ifdef LITE
		vec3 k = vec3(a.g, a.a, a.r) - .5;
#else
		vec3 k = vec3(texture(tex_a, lp.yz / 3.1 / cs).g, texture(tex_a, lp.zx / 3.1 / cs).g, texture(tex_a, lp.xy / 3.1 / cs).g) - .5;
#endif
		vec2 d = vec2(1.0, 0.0);                              // nothing broken near here: the same look without cutting holes
#ifndef WHOLE
#ifdef LITE
		if (!IN_SHADOW_PASS) {                                // the shadow of a hull with holes is that of the whole hull
		vec3 j = textureLod(tex_a, (abs(ln.x) > .6 ? lp.yz : abs(ln.y) > .6 ? lp.zx : lp.xy) / 13.0 / cs, 2.0).rgb - .5;
#else
		{
		vec3 j = vec3(texture(tex_a, lp.yz / 13.0 / cs).r, texture(tex_a, lp.zx / 13.0 / cs).r, texture(tex_a, lp.xy / 13.0 / cs).r) - .5;
#endif
		d = texture(dmg, ((g / cs + j * 9.0 + k * 2.2) / 5.0 + grid * .5) / grid).rg;
		if (d.r < .5) discard;
		}
#endif
		scorch = smoothstep(1.0, .68, d.r + k.x * .5);
		hot = d.g * smoothstep(.70, .5, d.r + k.y * .25);
		grow = d.g * smoothstep(.72, .97, d.r);                   // alive and still warm: freshly rebuilt
	}
#endif
#ifdef LITE
	vec4 f = vec4(.5); if (px0 * 5.3 < tile * .02) f = tri(tex_a, tp * 5.3, w);                        // finer than a pixel from afar
#else
	vec4 f = tri(tex_a, tp * 5.3, w);
#endif
	if (id == 2) c.rgb = livery;
	bool painted = q.x < .5 && q.z < .01 && id != 8;
	vec3 col = c.rgb * (1.0 + (COLOR.b - .5) * 2.0 * q.w);
	float rough = c.a + (a.w - .5) * .28;
	bool big = id >= 18;
	if (big && id < 21) {                                      // block panelling at three scales sells the size
		float b = hh(floor(lp / vec3(234., 130., 130.) + .37)) * .45 + hh(floor(lp / vec3(68., 38., 38.) + .23)) * .35 + mix(.5, hh(floor(lp / vec3(32., 13., 13.) + .31)), smoothstep(14., 5., px0)) * .2;
		col *= 1.0 + (b - .5) * 1.5; rough += (b - .5) * .3;
	}
	if (id == 9) col = mix(col, vec3(.022), step(.5, fract((lp.x + lp.y + lp.z) / .7)));
	col = mix(col, vec3(.055, .05, .045), smoothstep(.42, .75, a.r) * (big ? .22 : .55));
	float ao = COLOR.r;
	col = mix(col, vec3(.02, .018, .016), (1.0 - smoothstep(.05, .62, ao)) * .62);
	float metal = q.x;
	if (painted) {
		float streak = smoothstep(.55, .8, texture(tex_a, vec2(lp.x / (tile * 3.0), (lp.y + lp.z) / (tile * .55))).b);
		col = mix(col, vec3(.40, .39, .37), streak * (big ? .04 : .16));
		float px = px0, near = 1.0 - smoothstep(.12, .7, px);
		float e = mix(.25, 1.0, near) * clamp(COLOR.g * smoothstep(.40, .55, f.g) + smoothstep(.70, .76, f.g * .6 + a.g * .4), 0.0, 1.0) * q.y * (big ? .3 : 1.0);
		col = mix(col, vec3(.36, .35, .34), e * .8); metal = mix(metal, .9, e); rough -= e * .16;
	} else if (q.x > .5) col = mix(col, vec3(.55), COLOR.g * .4);
	if (mark.z > 0. && abs(ln.z) > .3) {
		vec2 mu = vec2((lp.x - mark.x) * sign(ln.z), mark.y - lp.y) / vec2(mark.z, mark.z * .5) + .5; if (all(greaterThan(mu, vec2(0.))) && all(lessThan(mu, vec2(1.)))) { vec4 mk = texture(tex_mark, mu); col = mix(col, mk.rgb * mk.rgb * .8, mk.a * smoothstep(.3, .5, abs(ln.z)) * (.55 + .45 * smoothstep(.25, .5, a.r + a.g * .3))); }
	}
	// scribed panels and fasteners
	if (panel > 0.0 && q.z < .01 && (id < 3 || id == 17 || (big && id < 21))) {
		vec3 pt = lp / tile * 1.6 + COLOR.b * 3.1;
		vec4 h = tri(tex_n, pt, w); vec2 nx = h.xy * 2.0 - 1.0;
		vec3 t1 = normalize(abs(n.y) > .8 ? cross(n, vec3(1, 0, 0)) : cross(n, vec3(0, 1, 0))), t2 = cross(n, t1);
		n = normalize(n + (t2 * nx.x + t1 * nx.y) * .55 * panel);
		col *= mix(.45, 1.0, h.z); rough += (1.0 - h.z) * .2;
	}
	vec3 em = c.rgb * q.z;
	if (q.z > .01) col *= .12;
	if (id == 16) em *= drive;
	if (id >= 13 && id <= 15) em *= .25 + 1.7 * heat;
	if (id == 24) em *= .35 + charge * 9.0 + drive * .8;
	if (id == 25) em *= .5 + heat * 3.5;
	if ((id == 19 || id == 20) && px0 < 30.0) {               // lit windows
		vec3 an = abs(ln); vec2 u = an.x > an.y && an.x > an.z ? lp.yz : an.y > an.z ? lp.xz : lp.xy; u /= vec2(15., 10.);
		vec2 ce = floor(u), fr = (fract(u) - .5) * vec2(15., 10.); float r = max(1.1, px0 * .8), on = step(.85, hh(vec3(ce, float(id)))) * step(.46, texture(tex_a, u / 90.0).r);
		em += vec3(1., .66, .36) * on * smoothstep(r, r * .4, length(fr)) * 5.0 * (1.1 / r) * (1.0 - wreck);
	}
	if (drive < 0.0) em = vec3(0.0);                           // nobody aboard any more: every lamp and window is dark
#ifdef DAMAGE
	if (cell > 40.0 && length(lp.yz) > 420.0) {
		float rr = length(lp.yz), flick = .75 + .25 * sin(TIME * 9.0 + lp.x * .05 + atan(lp.y, lp.z) * 12.0);
		float rib = .35 + .65 * step(.35, fract(atan(lp.y, lp.z) * 18.0));
		em += mix(vec3(.5, .03, .004), vec3(2.4, .7, .14), smoothstep(.4, 1.1, heat)) * smoothstep(.12, 1.0, heat) * band(radx, lp.x) * smoothstep(420., 520., rr) * smoothstep(835., 795., rr) * rib * 1.5;
		em += vec3(.55, .75, 1.6) * coil * band(coilx, lp.x) * smoothstep(420., 520., rr) * flick * 1.4;
		em += vec3(.45, .38, 1.5) * field * smoothstep(110., 60., abs(lp.x - ringx)) * smoothstep(860., 930., rr) * (.5 + .5 * sin(atan(lp.y, lp.z) * 24.0 - TIME * 5.0)) * 1.6;
	}
#endif
	float burn = max(scorch, wreck * (.72 + .28 * smoothstep(.3, .6, a.r)));
	col = mix(col, vec3(.012, .011, .010), burn * (.72 + .28 * a.r)); rough = mix(rough, .92, burn); metal *= 1.0 - burn; em *= 1.0 - step(.3, burn);
	em += (vec3(.55, .022, .002) * smoothstep(.05, .5, hot) + vec3(1.6, .34, .03) * smoothstep(.35, .8, hot) + vec3(5.0, 3.0, 1.2) * smoothstep(.7, 1.0, hot));
	if (grow > .01) {                                         // nano lattice: bright seams crawling over raw metal
		vec3 h = abs(fract(lp / (cell * .11)) - .5); float e = 1.0 - smoothstep(.02, .10, min(min(max(h.x, h.y), max(h.y, h.z)), max(h.x, h.z)));
		float wave = .5 + .5 * sin(dot(lp, vec3(1., 1.3, .8)) / cell * 5.0 - TIME * 7.0);
		col = mix(col, vec3(.03, .05, .05), grow * .7); em += vec3(.18, 2.6, 1.8) * grow * (e * 1.6 + .22) * (.35 + wave);
	}
#ifdef DAMAGE
	for (int i = 0; i < hitn; i++) {
		vec3 e = lp - hits[i].xyz; float r = length(e) / hitr[i]; if (r > 1.6) continue;
		float ragged = r + (a.g - .5) * .7 + (a.r - .5) * .4, soot = smoothstep(1.25, .35, ragged), pit = smoothstep(.42, .12, ragged), h = hits[i].w * smoothstep(1., .05, ragged);
		col = mix(col, vec3(.014, .012, .011), soot * .8); rough = mix(rough, .35, pit); metal = mix(metal, .8, pit);
		em += vec3(.8, .035, .003) * smoothstep(.02, .3, h) + vec3(2.6, .55, .05) * smoothstep(.25, .6, h) + vec3(6., 4., 1.9) * smoothstep(.6, 1., h);
	}
#endif
	if (!FRONT_FACING) { col *= .25; n = -n; ao *= .5; }
	ALBEDO = col; METALLIC = metal; ROUGHNESS = clamp(rough, .05, 1.0); EMISSION = em;
	AO = mix(.25, 1.0, smoothstep(0.0, .7, ao)); AO_LIGHT_AFFECT = .35;
	NORMAL = normalize((VIEW_MATRIX * vec4(MODEL_NORMAL_MATRIX * n, 0.0)).xyz);
}
