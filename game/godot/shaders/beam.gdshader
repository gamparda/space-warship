shader_type spatial;
// The path of a heavy shell through its own ionised trail: a hard core that goes out at once and a braid of light that lingers. Cylinder along Y.
render_mode unshaded, blend_add, cull_back, shadows_disabled, depth_draw_never, fog_disabled;
instance uniform vec4 tint = vec4(.55, .78, 1., 1.);
instance uniform vec4 what = vec4(0.);             // age, seed, length / width
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
void fragment() {
	float t = what.x, along = UV.y * 2., f = abs(dot(normalize(NORMAL), normalize(VIEW))); float core = pow(f, 26.) * pow(1. - t, 9.) * 9.;
	float s = along * what.z * .02; float braid = texture(noise, vec2(UV.x + s * .35 + what.y, s * .5 - t * .15)).r * .7 + texture(noise, vec2(UV.x * 2. - s * .5, s + what.y)).g * .5;
	float haze = pow(f, 2.2) * smoothstep(mix(.25, .72, t), mix(.55, 1.05, t), braid) * pow(1. - t, 1.7) * 1.5; ALBEDO = (mix(tint.rgb, vec3(1.), .7) * core + tint.rgb * haze) * tint.a;
}
