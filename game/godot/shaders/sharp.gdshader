// Brings back the edge that smoothing and stretching take away; keeps between the darkest and the brightest neighbour, so no halos.
shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
uniform float amount = 0.0;
void fragment() {
	vec4 o = texture(TEXTURE, UV); vec3 c = o.rgb;          // where there is glass the ship outside shows through: alpha stays as it is
	if (amount > 0.001) {
		vec2 p = TEXTURE_PIXEL_SIZE; vec3 a = texture(TEXTURE, UV + vec2(p.x, 0.0)).rgb, b = texture(TEXTURE, UV - vec2(p.x, 0.0)).rgb, d = texture(TEXTURE, UV + vec2(0.0, p.y)).rgb, e = texture(TEXTURE, UV - vec2(0.0, p.y)).rgb;
		vec3 lo = min(c, min(min(a, b), min(d, e))), hi = max(c, max(max(a, b), max(d, e))), w = sqrt(clamp(min(lo, 1.0 - hi) / max(hi, 0.001), 0.0, 1.0)) * -mix(0.0, 0.2, amount);
		c = clamp(((a + b + d + e) * w + c) / (1.0 + 4.0 * w), 0.0, 1.0);
	}
	COLOR = vec4(c, o.a);
}
