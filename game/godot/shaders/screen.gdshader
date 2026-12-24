// A display: one region of the shared picture, with scan lines, tearing when the ship is hit, and nothing at all without power.
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap;
instance uniform vec4 region = vec4(0.0, 0.0, 1.0, 1.0);
instance uniform float seed = 0.0;
instance uniform float px = 360.0;
global uniform vec4 in_glow;
global uniform float in_glitch;
global uniform float in_hurt;
void fragment() {
	vec2 u = UV; float t = floor(TIME * 24.0) + seed, row = floor(u.y * 34.0), h = fract(sin(row * 91.7 + t * 13.1) * 43758.5);
	u.x += (step(1.0 - in_glitch * .55, h)) * (h - .5) * .22 * in_glitch;
	vec3 c = texture(tex, region.xy + clamp(u, .002, .998) * region.zw).rgb;
	float fw = fwidth(UV.y) * px, line = mix(.86 + .14 * sin(UV.y * px * PI), .93, smoothstep(.25, .8, fw)); vec2 v = UV * (1.0 - UV); float vg = pow(clamp(v.x * v.y * 18.0, 0.0, 1.0), .22);
	float on = clamp(in_glow.a, 0.0, 1.0) * (1.0 - in_glitch * .5 * step(.72, fract(sin(t * 7.7) * 9753.1)));
	float own = fract(sin(seed * 12.9) * 4375.5), k = in_hurt * 1.15 - .18 - own; float crack = 0.0;
	if (in_hurt > .02 && k > -.18) {                                                             // broken glass: rays from where something hit it, then nothing at all
		vec2 q = (UV - vec2(.3 + .4 * own, .35 + .3 * fract(own * 7.0))) * vec2(1.5, 1.0); float an = atan(q.y, q.x) * 1.75 + own * 6.0, w = fract(an + .09 * sin(length(q) * 23.0 + floor(an) * 5.0)) - .5;
		crack = smoothstep(.05, .0, abs(w) * length(q)) * .5 + smoothstep(.02, .0, abs(fract(length(q) * 3.1 + floor(an) * .37) - .5)) * .25; on *= k > 0.0 ? .02 + .5 * step(.93, fract(sin(floor(TIME * 9.0) + own * 40.0) * 917.3)) * step(k, .15) : .75 + .25 * step(.3, fract(sin(t * 3.3) * 753.1));
	}
	ALBEDO = (c * 1.75 * line + vec3(.006, .014, .02)) * vg * on * (1.0 - crack) + vec3(.003) + vec3(.03, .034, .038) * crack;
}
