shader_type spatial;
// The shield the pylons hold up: nearly nothing until something hits it.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 tint = vec3(.25, .62, 1.); uniform float power = 1.; uniform float size = 6000.; uniform vec4 hit[4]; varying vec3 dir;          // hit: direction from the middle, seconds since
float hex(vec2 p) { p = abs(p); return max(dot(p, vec2(.5, .8660254)), p.x); }
void vertex() { dir = normalize(VERTEX); }
void fragment() {
	vec3 n = normalize(dir); float rim = pow(1. - abs(dot(normalize(NORMAL), normalize(VIEW))), 3.5); vec2 uv = vec2(atan(n.z, n.x) * 9. * max(.3, floor(sqrt(max(0., 1. - n.y * n.y)) * 4. + .5) / 4.), asin(clamp(n.y, -1., 1.)) * 9.) * 1.6;
	vec2 r = vec2(1., 1.7320508), a = mod(uv, r) - r * .5, b = mod(uv - r * .5, r) - r * .5, g = dot(a, a) < dot(b, b) ? a : b; float px = fwidth(uv.y), e = smoothstep(.05 + px, .0, .5 - hex(g)) * smoothstep(.5, .1, px); vec2 id = uv - g; float s = fract(sin(dot(id, vec2(12.9, 78.2))) * 43758.5);
	float w = .015 + .05 * pow(max(0., sin(TIME * .9 + s * 40.)), 12.); float x = 0.; for (int i = 0; i < 4; i++) if (hit[i].w < 1.6) { float q = acos(clamp(dot(n, hit[i].xyz), -1., 1.)), t = hit[i].w; x += exp(-abs(q - t * .55) * 16.) * exp(-t * 2.4) * 2.2 + exp(-q * 13.) * exp(-t * 4.5) * 4.; }
	ALBEDO = tint * power * (rim * .15 + e * (w * .7 + x + rim * .13) + x * .14);
}
