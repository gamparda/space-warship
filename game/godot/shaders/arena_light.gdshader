shader_type spatial;
// All the small lights of a place in one go: beacons, buoys, fires, a battle far away. Never smaller than two points on the screen, only fainter.
// COLOR: colour, a strength. INSTANCE_CUSTOM: x phase, y turns a second (0: steady), z how much of a turn it is lit, w 0 lamp, 1 fire, 2 flashes of a far battle
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
uniform float gain = 1.; uniform float clear = 0.;
varying vec3 col; varying vec2 u; varying float star;
void vertex() {
	vec3 c = (VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.)).xyz; float s = length(MODEL_MATRIX[0].xyz), d = max(1., -c.z), px = 2. * d / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y); float k = max(s, px * 2.4), t = fract(TIME * INSTANCE_CUSTOM.y + INSTANCE_CUSTOM.x), on = 1.;
	if (INSTANCE_CUSTOM.w < .5) { if (INSTANCE_CUSTOM.y > 0.) on = smoothstep(0., .04, t) * exp(-max(0., t - INSTANCE_CUSTOM.z) * 26.); }
	else if (INSTANCE_CUSTOM.w < 1.5) on = .55 + .45 * sin(TIME * 11. + INSTANCE_CUSTOM.x * 40.) * sin(TIME * 7.3 + INSTANCE_CUSTOM.x * 91.);
	else { float n = floor(TIME * INSTANCE_CUSTOM.y + INSTANCE_CUSTOM.x), r = fract(sin(n * 12.99 + INSTANCE_CUSTOM.x * 78.2) * 43758.5); on = step(.55, r) * exp(-t * 14.) + step(.8, r) * exp(-abs(t - .3) * 22.) * .7; k *= .6 + r * .8; }
	col = COLOR.rgb * COLOR.a * on * gain * min(1., s / k * 1.6); star = INSTANCE_CUSTOM.w; u = VERTEX.xy * 2.; vec4 p = PROJECTION_MATRIX * vec4(c + vec3(VERTEX.xy * 2. * k, 0.), 1.); if (on * COLOR.a < .004) p = vec4(2., 2., 2., 1.); POSITION = p;
}
void fragment() { float r = length(u); if (r > 1.) discard; float g = exp(-r * r * 26.) * 2.4 + max(0., .06 / (r * r * 9. + .05) - .0066) ; if (star < .5) g += max(0., .012 / (abs(u.x * u.y) * 60. + .02) - .02) * (1. - r) * .5; ALBEDO = col * g * smoothstep(1., .5, r); }
