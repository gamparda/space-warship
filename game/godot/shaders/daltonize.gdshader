// For eyes that do not tell some colours apart: what would be lost is moved into colours and brightness they do see (Fidaner, Lin, Ozguven).
shader_type canvas_item;
render_mode unshaded;
uniform sampler2D screen : hint_screen_texture, filter_nearest;
uniform int kind = 0;          // 1 red (protan), 2 green (deutan), 3 blue (tritan)
uniform float amount = 1.0;
void fragment() {
	vec3 c = texture(screen, SCREEN_UV).rgb, l = mat3(vec3(17.8824, 3.45565, 0.0299566), vec3(43.5161, 27.1554, 0.184309), vec3(4.11935, 3.86714, 1.46709)) * c, s = l;
	if (kind == 1) s.x = 2.02344 * l.y - 2.52581 * l.z; else if (kind == 2) s.y = 0.494207 * l.x + 1.24827 * l.z; else s.z = -0.395913 * l.x + 0.801109 * l.y;
	vec3 r = mat3(vec3(0.0809444479, -0.0102485335, -0.000365296938), vec3(-0.130504409, 0.0540193266, -0.00412161469), vec3(0.116721066, -0.113614708, 0.693511405)) * s, e = c - r;
	vec3 m = kind == 3 ? vec3(e.r + 0.7 * e.b, e.g + 0.7 * e.b, 0.0) : vec3(0.0, e.g + 0.7 * e.r, e.b + 0.7 * e.r);
	COLOR = vec4(clamp(c + m * amount, 0.0, 1.0), 1.0);
}
