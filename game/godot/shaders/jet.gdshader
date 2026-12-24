shader_type spatial;
// Gas and fire that stream out of a muzzle or a hole. The mesh is an open cone along +Y, its mouth at the bottom.
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
instance uniform vec4 tint = vec4(1., .6, .3, 1.);
instance uniform vec4 what = vec4(0.);             // age, seed, flow speed, how ragged
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
void fragment() {
	float t = 1. - clamp(UV.y * 2., 0., 1.); float side = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 1.6);
	vec2 u = vec2(UV.x * 2. + what.y, sqrt(t) * .7 - TIME * what.z); float n = texture(noise, u).r * .65 + texture(noise, u * vec2(2., 2.3) + .31).g * .55;
	float body = smoothstep(what.w * (.25 + .75 * t), what.w * (.25 + .75 * t) + .5, n + .28 * (1. - t)); float i = side * (exp(-t * 5.) - .0067) * (1. - t) * mix(1., body, min(1., what.w * 2.)) * pow(1. - what.x, 1.6);
	ALBEDO = mix(tint.rgb, vec3(1.), .6 * exp(-t * 9.) * (1. - what.x)) * i * tint.a;
}
