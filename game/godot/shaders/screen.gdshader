// A display: one region of the shared picture, with scan lines, tearing when the ship is hit, and nothing at all without power.
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap;
instance uniform vec4 region = vec4(0.0, 0.0, 1.0, 1.0);
instance uniform float seed = 0.0;
instance uniform float px = 360.0;
global uniform vec4 in_glow;
global uniform float in_glitch;
void fragment() {
	vec2 u = UV; float t = floor(TIME * 24.0) + seed, row = floor(u.y * 34.0), h = fract(sin(row * 91.7 + t * 13.1) * 43758.5);
	u.x += (step(1.0 - in_glitch * .55, h)) * (h - .5) * .22 * in_glitch;
	vec3 c = texture(tex, region.xy + clamp(u, .002, .998) * region.zw).rgb;
	float fw = fwidth(UV.y) * px, line = mix(.86 + .14 * sin(UV.y * px * PI), .93, smoothstep(.25, .8, fw)); vec2 v = UV * (1.0 - UV); float vg = pow(clamp(v.x * v.y * 18.0, 0.0, 1.0), .22);
	float on = clamp(in_glow.a, 0.0, 1.0) * (1.0 - in_glitch * .5 * step(.72, fract(sin(t * 7.7) * 9753.1)));
	ALBEDO = (c * 1.75 * line + vec3(.006, .014, .02)) * vg * on + vec3(.003);
}
