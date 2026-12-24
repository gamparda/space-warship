// A real mirror where a second picture of the room is drawn for it (seen), otherwise what the room's reflection probe knows. Cracks with damage.
shader_type spatial;
uniform sampler2D seen : filter_linear, repeat_disable;
uniform sampler2D dust : repeat_enable, filter_linear_mipmap;
uniform bool live = false;
uniform vec4 at;                  // x from, x to, y from, y to
uniform bool by_uv = false;        // the place on the glass comes from the mesh, for mirrors on any wall
global uniform float in_hurt;
varying vec3 wp;
void vertex() { wp = by_uv ? vec3(mix(at.x, at.y, UV.x), mix(at.z, at.w, UV.y), 0.0) : (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
vec2 h2(vec2 p) { return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453); }
void fragment() {
	vec2 u = (wp.xy - at.xz) / (at.yw - at.xz); float line = 0.0; vec2 shift = vec2(0.0);
	for (int i = 0; i < 3; i++) {                                // each blow breaks it from one point outwards
		float k = smoothstep(.22 + .2 * float(i), .26 + .2 * float(i), in_hurt); if (k <= 0.0) continue;
		vec2 c = vec2(at.x + (at.y - at.x) * (.22 + .31 * float(i)), at.z + .55 - .12 * float(i)), v = wp.xy - c; float r = length(v), an = atan(v.y, v.x) / TAU * 17.0, id = floor(an + .35 * sin(r * 7.0 + float(i))), f = fract(an + .35 * sin(r * 7.0 + float(i))); if (r > 1.3) continue;
		float rays = smoothstep(.0055, .001, min(f, 1.0 - f) * r * TAU / 17.0) * step(r, .35 + h2(vec2(id, float(i))).x * .95), rn = floor(r / .11 + h2(vec2(id, 3.0)).x), rg = fract(r / .11 + h2(vec2(id, 3.0)).x), rings = smoothstep(.0045, .001, min(rg, 1.0 - rg) * .11) * step(h2(vec2(id, rn)).y, .5) * step(r, .5);
		line = max(line, max(rays, rings) * k); shift += (h2(vec2(id, r < .5 ? rn : 9.0) + float(i) * 7.0) - .5) * .02 * k * smoothstep(1.3, .2, r);
	}
	float s = texture(dust, wp.xy * .7).r, edge = min(min(u.x * (at.y - at.x), (1.0 - u.x) * (at.y - at.x)), min(u.y, 1.0 - u.y) * (at.w - at.z)); float drops = smoothstep(.62, .80, texture(dust, wp.xy * 3.1 + .3).r) * smoothstep(.32, .0, u.y);
	float film = clamp(.012 + .05 * smoothstep(.55, .9, s) + .10 * drops + .10 * smoothstep(.035, .0, edge), 0.0, 1.0);
	ALBEDO = live ? vec3(0.0) : vec3(.86, .88, .87); METALLIC = live ? 0.0 : 1.0; ROUGHNESS = live ? .9 : .05; SPECULAR = live ? 0.0 : .5;
	vec3 e = vec3(0.0); if (live) { e = textureLod(seen, vec2(1.0 - u.x, 1.0 - u.y) + vec2(-shift.x, shift.y), 0.0).rgb * vec3(.88, .91, .90); e = mix(e, vec3(dot(e, vec3(.33)) * .5 + .03), film); }
	e = mix(e, e * .08 + .01, line); if (line > .3) { ALBEDO = vec3(.3); METALLIC = 0.0; ROUGHNESS = .3; } EMISSION = e;
}
