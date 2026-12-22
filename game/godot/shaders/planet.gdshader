shader_type spatial;
// Worlds we have maps of.
render_mode unshaded, depth_draw_never, cull_front, shadows_disabled, fog_disabled;
#include "planet.gdshaderinc"
uniform sampler2D day : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D west : source_color, filter_linear_mipmap_anisotropic, repeat_disable;       // the sharp map comes in two halves
uniform sampler2D east : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D night : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_black;
uniform sampler2D clouds : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_black;
uniform sampler2D water : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_black;
uniform sampler2D bumps : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_black;
uniform sampler2D ring_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float fine = 0.; uniform float bump = 0.; uniform float texels = 8192.; uniform float grain = .10; uniform float drift = 0.; uniform float bright = 1.; uniform float soft = .12;
vec4 band(float r) { vec4 c = texture(ring_tex, vec2(clamp((r - ring.x) / (ring.y - ring.x), 0., 1.), .5)); return vec4(c.rgb * .85, c.a * step(ring.x, r) * step(r, ring.y)); }
vec4 look(sampler2D s, vec2 uv, vec2 gx, vec2 gy) { return textureGrad(s, uv, gx, gy); }
vec3 skin(vec3 n, vec3 m, vec3 view, float foot, out float shine) {
	shine = 0.; float lon = atan(-n.z, n.x), lat = asin(clamp(n.y, -1., 1.)), co = max(cos(lat), .02); vec2 uv = vec2(.5 + lon / TAU, .5 - lat / PI);
	vec3 nx = dFdx(n), ny = dFdy(n); vec3 e = normalize(vec3(n.z, 0., -n.x) + vec3(1e-6, 0., 0.)), u = cross(n, e); e = -vec3(-n.z, 0., n.x) / max(length(n.xz), 1e-4); e = vec3(n.z, 0., -n.x) / max(length(n.xz), 1e-4); u = cross(n, e);      // east and north
	vec2 gx = vec2(dot(nx, e) / (co * TAU), -dot(nx, u) / PI), gy = vec2(dot(ny, e) / (co * TAU), -dot(ny, u) / PI);
	vec3 c = look(day, uv, gx, gy).rgb;
	if (fine > 0.) { vec2 w = vec2(uv.x * 2., uv.y); vec3 f = w.x < 1. ? textureGrad(west, w, gx * vec2(2., 1.), gy * vec2(2., 1.)).rgb : textureGrad(east, w - vec2(1., 0.), gx * vec2(2., 1.), gy * vec2(2., 1.)).rgb; c = mix(c, f, fine); }
	c = mix(vec3(dot(c, vec3(.3, .55, .15))), c, .86) * bright;
	float tx = foot * texels * mix(1., 2.6, fine) / TAU, near = smoothstep(.8, .12, tx);                    // map points per pixel: below one, invented grain takes over
	if (near > 0.) { float g = fbm(n * texels * .35, 5) - .48; c *= 1. + g * grain * 5. * near; }
	vec3 wn = m;
	if (bump > 0.) { vec2 b = look(bumps, uv, gx, gy).rg * 2. - 1.; vec3 k = n + (e * b.x + u * b.y) * bump; if (near > 0.) { vec3 p = n * texels * .5; float a0 = fbm(p, 3); k += near * bump * .5 * vec3(fbm(p + vec3(.2, 0, 0), 3) - a0, fbm(p + vec3(0, .2, 0), 3) - a0, fbm(p + vec3(0, 0, .2), 3) - a0); } wn = normalize(transpose(spin) * k); }
	float d = dot(wn, sun), dm = dot(m, sun), lit = max(0., d) * smoothstep(-soft, soft, dm) ; lit = mix(lit, smoothstep(-soft, .75, dm) * .85, step(.2, soft)); float wet = texture(water, uv).r;
	float cl = 0.; if (thick > 0. && texels > 100.) { cl = pow(look(clouds, uv + vec2(drift, 0.), gx, gy).r, 1.55); if (near > 0. && cl > .02) cl = clamp(cl + (fbm(n * 900., 5) - .48) * .5 * near * cl * 2., 0., 1.); }
	if (wet > .01) c = mix(c, c * vec3(.62, .70, .72) + vec3(.003, .006, .010), wet);
	vec3 o = c * light * lit; o += c * light2 * max(dot(m, sun2), 0.);
	if (wet > .01) { vec3 h = normalize(sun + view); float s = max(dot(m, h), 0.); o += light * (pow(s, 60.) * .16 + pow(s, 500.) * .22) * wet * (1. - cl) * (1. - cl) * smoothstep(0., .1, dm); }
	float shade = cl > .001 || thick <= 0. ? 1. : 1. - .5 * texture(clouds, uv + vec2(drift, 0.) + vec2(dot(sun, transpose(spin) * e), -dot(sun, transpose(spin) * u)) * .0012).r;
	o *= shade; o = mix(o, vec3(.92, .94, .97) * light * smoothstep(-.06, .7, dm) * .92 + light2 * .5 * max(dot(m, sun2), 0.), cl * .94);
	o += look(night, uv, gx, gy).rgb * vec3(1., .82, .55) * smoothstep(.05, -.12, dm) * (1. - cl * .75) * .9;
	return o + c * light * .003;
}
#include "planet_end.gdshaderinc"
