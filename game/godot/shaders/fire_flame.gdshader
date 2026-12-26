// A burning place in one draw: billows of smoke, flames, embers, all of them pictures turned to the eye. Each instance: when it catches (0..1 of the heat),
// what it is (0 flame, .5 billow, 1 ember), a number of its own, how wide. Nothing is worked out on the processor but the heat.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
#ifndef FAST
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
#endif
uniform float heat = 0.0;
uniform float top = 2.6;          // the ceiling
global uniform vec4 in_white;
varying flat vec4 own; varying flat float k; varying flat float ph; varying float deep;

void vertex() {
	own = INSTANCE_CUSTOM; vec3 at = MODEL_MATRIX[3].xyz; float tall = length(MODEL_MATRIX[1].xyz), base = at.y; k = smoothstep(own.x, own.x + .22, heat);
	vec3 right = normalize(vec3(INV_VIEW_MATRIX[0].x, 0.0, INV_VIEW_MATRIX[0].z)), up = vec3(0.0, 1.0, 0.0); float x = VERTEX.x, y = VERTEX.y; ph = 0.0;
	if (own.y < .25) { float h = tall * (.35 + .65 * k); at += right * x * own.w * tall * (.55 + .45 * k) + up * y * h; }
	else {
		vec3 cu = INV_VIEW_MATRIX[1].xyz, cr = INV_VIEW_MATRIX[0].xyz; float s;
		if (own.y < .75) {
			ph = fract(TIME * .23 + own.z * 7.31); s = tall * (.55 + ph * 1.25); at.y = mix(at.y + tall * .7, base + top - .45, pow(ph, .8)); at += vec3(sin(own.z * 40.0 + ph * 2.3), 0.0, cos(own.z * 57.0 + ph * 1.9)) * ph * .5;
			at += (cr * x + cu * (y - .5)) * s;
		} else {
			ph = fract(TIME * (.38 + .3 * fract(own.z * 13.7)) + own.z * 5.0); s = tall; at.y += .2 + ph * min(top - .4, 2.3); at += vec3(sin(own.z * 91.0 + ph * 7.0), 0.0, cos(own.z * 67.0 + ph * 6.0)) * (.12 + ph * .42);
			at += (cr * x + cu * (y - .5) * 1.7) * s;
		}
	}
	vec4 v = VIEW_MATRIX * vec4(at, 1.0); deep = -v.z; POSITION = k > .001 ? PROJECTION_MATRIX * v : vec4(0.0, 0.0, -2.0, 1.0);
}

void fragment() {
	float x = UV.x * 2.0 - 1.0, y = 1.0 - UV.y, soft = smoothstep(.1, .7, deep);
#ifndef FAST
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, textureLod(depth, SCREEN_UV, 0.0).r, 1.0); float gap = -v.z / v.w - deep;
#endif
	if (own.y < .25) {
		float t = TIME * (.85 + .3 * own.z) + own.z * 37.0;
		float a = texture(noise, vec2(UV.x * .22 + own.z * 3.1, y * .30 - t * .42)).r, b = texture(noise, vec2(UV.x * .55 - own.z * 5.7 + a * .12, y * .62 - t * .95)).r;
		x += (a - .5) * 1.5 * y; float w = mix(.80, .10, pow(y, .85)) * smoothstep(-.10, .13, y);
		float f = (1.0 - abs(x) / max(w, .02)) * .95 + (b - .52) * (1.5 + 2.2 * y) - y * .30; f = clamp(f, 0.0, 1.0) * smoothstep(1.0, .72, y) * smoothstep(1.0, .8, abs(UV.x * 2.0 - 1.0));
		float hot = f * (1.15 - y * .55), al = smoothstep(.02, .34, f) * soft * smoothstep(0.0, .3, k);
#ifndef FAST
		al *= smoothstep(-.02, .22, gap + .06);
#endif
		vec3 c = mix(vec3(.62, .045, .004), vec3(1.55, .33, .022), smoothstep(.08, .42, hot)); c = mix(c, vec3(2.7, 1.12, .20), smoothstep(.40, .80, hot)); c = mix(c, vec3(3.3, 2.2, .85), smoothstep(.82, 1.08, hot));
		ALBEDO = c * al; ALPHA = al * mix(.30, .86, smoothstep(.05, .5, f));
	} else if (own.y < .75) {
		vec2 q = vec2(x, y * 2.0 - 1.0); float r = length(q), a = own.z * 6.0 + ph * .9; q = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * q;
		float n = texture(noise, q * .17 + own.z * 3.0).r * .65 + texture(noise, q * .43 - own.z * 2.0 + ph * .12).r * .35, al = smoothstep(.95, .1, r + (n - .5) * 1.5) * smoothstep(0.0, .12, ph) * smoothstep(1.0, .62, ph) * .52 * k * soft;
#ifndef FAST
		al *= smoothstep(0.0, .45, gap);
#endif
		vec3 c = vec3(.010, .009, .008) + in_white.rgb * in_white.a * .010 * (.5 + n) + vec3(.62, .15, .02) * pow(1.0 - ph, 5.0) * n * .8;
		ALBEDO = c * al; ALPHA = al;
	} else {
		float r = length(vec2(x, y * 2.0 - 1.0)), al = smoothstep(1.0, .25, r) * (1.0 - ph) * step(.25, fract(own.z * 31.0 + TIME * 3.0)) * k * soft; ALBEDO = vec3(5.0, 1.5, .25) * al; ALPHA = al * .3;
	}
}
