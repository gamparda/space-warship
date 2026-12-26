// The small window in a door behind which it burns.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_mix;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform float heat = 0.0;
uniform float cold = 0.0;          // no air behind it
global uniform vec4 in_white;
void fragment() {
	vec2 p = (UV * 2.0 - 1.0) * vec2(.62, 1.0), b = abs(p) - vec2(.30, .68); float d = length(max(b, 0.0)) + min(max(b.x, b.y), 0.0) - .24; if (d > .07) discard;
	float a = texture(noise, vec2(UV.x * .3, UV.y * .35 + TIME * .5)).r, n = texture(noise, vec2(UV.x * .5 + a * .2, UV.y * .5 + TIME * .9)).r, f = clamp(UV.y * 1.25 - .35 + (n - .5) * 1.8, 0.0, 1.0) * heat, wave = .85 + .15 * sin(TIME * 13.0 + n * 5.0);
	vec3 in_ = vec3(.010, .012, .015) + mix(vec3(.55, .07, .008) * heat, vec3(2.6, .95, .16), f * f) * wave * smoothstep(0.0, .25, heat); in_ = mix(in_, vec3(.05, .16, .30) * (.7 + .3 * a), cold);
	in_ += vec3(.05) * smoothstep(.03, .0, abs(p.x * .8 + p.y * .5 - .18)) * in_white.a * .15;
	vec3 rim = in_white.rgb * in_white.a * .05 * (.6 + .5 * smoothstep(.04, .0, d) * (1.0 - UV.y)) + vec3(.5, .12, .02) * heat * smoothstep(.05, .0, d) * .35 + .004;
	float edge = smoothstep(-.012, .012, d); ALBEDO = mix(in_, rim, edge); ALPHA = 1.0;
}
