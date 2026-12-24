// Lived-in rooms. UV: metres along the surface; UV2: baked light, one lamp group per channel; COLOR: paint. The lamps themselves are known,
// so relief catches their light and gloss mirrors them where they really hang.
uniform sampler2D tex_c : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D tex_n : repeat_enable, filter_linear_mipmap_anisotropic;   // normal x, y, roughness, height
uniform sampler2D tex_l : filter_linear;
uniform sampler2D tex_big : source_color, repeat_enable, filter_linear_mipmap;   // broad, faint differences from place to place
uniform vec2 lived = vec2(0.0);   // how much of them; whether it has a finer grain seen from close by
uniform vec3 scale = vec3(1.0);
uniform float size = 1.0;         // metres one picture covers
uniform float metal = 0.0;
uniform float bump = 1.0;
uniform float gloss = 1.0;        // below 1 smoother
uniform int kind = 0;             // 0 surface, 1 lamp, 2 red lamp, 3 screen glow, 4 water, 5 sign, 6 a picture with a roughness of its own
uniform bool baked = true;
uniform float wet = 0.0;          // water standing on the floor
uniform float base = 0.0;         // height of the deck
uniform vec4 tone = vec4(0.0);    // another colour for the third group of lamps (growing lamps)
uniform int lamps = 0;
uniform vec4 la[24];              // one end, half width
uniform vec4 lb[24];              // other end
uniform vec4 ln[24];              // where it shines
global uniform vec4 in_white;
global uniform vec4 in_red;
global uniform vec4 in_glow;
global uniform float in_hurt;
varying vec3 wp; varying vec3 wn;

void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); }

void fragment() {
	vec3 white = in_white.rgb * in_white.a, red = in_red.rgb * in_red.a, glow = (tone.a > 0.0 ? tone.rgb * tone.a : in_glow.rgb) * in_glow.a;
	if (kind >= 1 && kind <= 3) {
		float own = fract(floor(wp.x * .9) * .37 + floor(wp.z * .9) * .23 + .11), k = in_hurt * 1.05 - own, fl = step(.45, fract(sin(floor(TIME * 17.0) + own * 90.0) * 4375.5));
		vec3 e = kind == 1 ? white * 1.5 * (k > .12 ? .012 : k > 0.0 ? fl * .8 : 1.0) + .02 : kind == 2 ? red * 3.4 + vec3(.03, .004, .002) : glow * 1.6;
#ifdef LITE
		e *= min(1.0, 1.5 / max(max(e.r, e.g), max(e.b, 1e-3)));
#endif
		ALBEDO = vec3(0.0); ROUGHNESS = .6; EMISSION = e;
	} else {
		vec3 n0 = normalize(wn); if (!FRONT_FACING) n0 = -n0; vec3 V = normalize(CAMERA_POSITION_WORLD - wp);
		vec2 u = kind >= 5 ? UV : UV / size; vec4 c4 = texture(tex_c, u); vec3 col = c4.rgb * COLOR.rgb; vec4 m = vec4(.5, .5, .42, .5); if (kind != 5) m = texture(tex_n, u);
		vec3 n = n0; float rough = clamp(m.z * gloss, .04, 1.0), mt = metal, h = m.w;
		vec3 dx = dFdx(wp), dy = dFdy(wp); vec2 ux = dFdx(UV), uy = dFdy(UV); vec3 a = cross(dy, n0), b = cross(n0, dx), T = a * ux.x + b * uy.x, D = a * ux.y + b * uy.y; float q = inversesqrt(max(max(dot(T, T), dot(D, D)), 1e-20));
		vec2 k = (m.xy * 2.0 - 1.0) * bump; if (kind == 4) k = vec2(sin(wp.x * 70.0 + TIME * 1.7), cos(wp.z * 60.0 - TIME * 1.3)) * .02;
		if (kind != 5) { float det = dot(cross(dx, dy), n0) < 0.0 ? -1.0 : 1.0; n = normalize(n0 + (T * k.x - D * k.y) * q * det); }
#ifndef LITE
		if (lived.x > 0.0) {          // no two places of a wall alike; bare metal where the edges of painted things are knocked
			float big = texture(tex_big, UV * .071 + wp.xz * .013).r / .86 - 1.0, near = distance(CAMERA_POSITION_WORLD, wp); col *= 1.0 + big * lived.x; rough = clamp(rough - big * .5 * lived.x, .04, 1.0);
			if (lived.y > 0.0 && near < 1.8) { vec2 f = (texture(tex_n, u * 7.3 + .37).xy * 2.0 - 1.0) * bump * .7 * smoothstep(1.8, .5, near); n = normalize(n + (T * f.x - D * f.y) * q); }
			float e = 1.0 - COLOR.a; if (e > .01) { float w = texture(tex_big, UV * .9 + wp.yx * .31).g + texture(tex_n, UV * 1.7).z * .5, k2 = e * smoothstep(1.215, 1.135, w); col = mix(col, vec3(.40, .39, .375), k2 * .85); mt = mix(mt, .75, k2); rough = mix(rough, .38, k2); }
		}
#endif
		// what battle leaves: soot, and water from burst pipes on the floor
		if (in_hurt > .02 && kind != 5) { float s = texture(tex_n, wp.xz * .11 + wp.y * .17).z * .6 + texture(tex_c, wp.zy * .23 + wp.x * .19).g * .4, s2 = smoothstep(.55, .95, fract(s * 3.1 + wp.y * .21 + wp.x * .13)) * in_hurt; col = mix(col, vec3(.012, .011, .010), s2 * .75); rough = mix(rough, .9, s2 * .6); mt *= 1.0 - s2 * .6; }
		if (wet > .01 && n0.y > .8 && wp.y < base + .1) { float p = smoothstep(1.02 - wet * .75, 1.10 - wet * .75, .5 + .25 * sin(wp.x * 1.3 + .7) * sin(wp.z * 1.9) + .17 * sin(wp.x * 3.1 - wp.z * 2.3) + .12 * sin(wp.x * 7.3 + wp.z * 5.9) + (.5 - h) * .12); col *= 1.0 - .45 * p; rough = mix(rough, .045, p); n = normalize(mix(n, n0 + vec3(sin(wp.x * 21.0 + TIME * 2.1), 0.0, cos(wp.z * 23.0 - TIME * 1.8)) * .006, p)); }
		vec3 Lt = vec3(0.0), S = vec3(0.0); float lum = 1.0; vec3 l = vec3(0.0);
		if (baked) { l = texture(tex_l, UV2).rgb; l *= l * scale; }
		vec3 F0 = mix(vec3(.04), col, mt), R = reflect(-V, n); float NoV = clamp(dot(n, V), 1e-3, 1.0), al = rough * rough, d0 = 0.0, d1 = 0.0, sp = 0.0, fr = 0.0;
		int todo = lamps;
#ifdef LITE
		if (baked && rough > .5) { todo = 0; d0 = 1.0; d1 = 1.0 + (n.y - n0.y) * .9 + (n.x - n0.x + n.z - n0.z) * .25; }          // a dull surface has no glints: its relief is lit from above, without asking every lamp
#endif
		for (int i = 0; i < todo; i++) {
			vec3 p0 = la[i].xyz - wp, d = lb[i].xyz - la[i].xyz, mid = p0 + d * .5; float len2 = dot(d, d), far = dot(mid, mid); if (far > 60.0) continue;
			float t0 = clamp(-dot(p0, d) / len2, 0.0, 1.0); vec3 L = p0 + d * t0; float r2 = dot(L, L); vec3 Ld = normalize(mix(L, mid, .5)); float len = sqrt(len2), w = len * la[i].w / (r2 + len * sqrt(r2) * .5 + .02) * clamp(dot(ln[i].xyz, -Ld) * 1.2 + .05, 0.0, 1.0);
			d0 += w * max(dot(n0, Ld), 0.0); d1 += w * max(dot(n, Ld), 0.0);
			float RoD = dot(R, d), t = clamp((dot(R, p0) * RoD - dot(p0, d)) / max(len2 - RoD * RoD, 1e-4), 0.0, 1.0); L = p0 + d * t; vec3 off = dot(L, R) * R - L; L += off * clamp(la[i].w / max(length(off), 1e-4), 0.0, 1.0); float dl = length(L); L /= dl;
			float NoL = dot(n, L); if (NoL <= 0.0) continue; vec3 H = normalize(L + V); float NoH = clamp(dot(n, H), 0.0, 1.0), a2 = al * al, dd = NoH * NoH * (a2 - 1.0) + 1.0, wide = clamp(al + la[i].w / (dl * 2.0), 0.0, 1.0), tall = clamp(al + len / (dl * 3.0), 0.0, 1.0);
			float G = .5 / max(NoL * sqrt(NoV * NoV * (1.0 - a2) + a2) + NoV * sqrt(NoL * NoL * (1.0 - a2) + a2), 1e-4); float x = a2 / (PI * dd * dd) * G * NoL * (al / wide) * (al / tall) * clamp(dot(ln[i].xyz, -L) * 1.5 + .1, 0.0, 1.0) * 2.0 * la[i].w * len / (dl * dl); sp += x; fr += x * pow(1.0 - clamp(dot(H, V), 0.0, 1.0), 5.0);
		}
		if (baked) { float bump_ = d0 > 1e-4 ? mix(1.0, clamp(d1 / d0, .2, 2.0), .75) : 1.0; Lt = l.r * white * bump_ + l.g * red + l.b * glow; lum = smoothstep(.004, .10, l.r); }
		else Lt = white * (d1 * 1.1 + .05 + .03 * n.y) + red * (.12 + .05 * n.y) + glow * .02;
		S = (F0 * sp + (1.0 - F0) * fr) * white * 1.5 * lum;
		float cav = mix(1.0, smoothstep(-.1, .45, h), .35 * bump * float(kind == 0)); Lt = Lt * cav + vec3(.004, .005, .007);
		ALBEDO = col; METALLIC = mt; ROUGHNESS = rough; SPECULAR = .5; EMISSION = Lt * col * (1.0 - mt * .72) + S * cav; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); AO = clamp(.25 + dot(l, vec3(4.0, 3.0, 2.0)), 0.0, 1.0);
		if (!baked) AO = 1.0;
#ifdef SIGN
		ALPHA = c4.a;
#endif
	}
}
