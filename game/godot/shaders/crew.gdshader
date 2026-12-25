// The crew: one surface; the corner colour says which part it is and how deep it lies. Lit by the lamps of the room they stand in, worked out once for each of them.
shader_type spatial;
global uniform vec4 in_white;
global uniform vec4 in_red;
global uniform vec4 in_glow;
instance uniform vec3 suit : source_color = vec3(.23, .37, .54);
instance uniform vec3 trim : source_color = vec3(.93, .58, .25);
instance uniform vec3 skin : source_color = vec3(.90, .71, .60);
instance uniform vec3 hair : source_color = vec3(.33, .23, .17);
instance uniform vec4 lit = vec4(0.0, 1.0, 0.0, .3);     // from where most light comes, times its strength; light from all round
varying flat int part;
void vertex() { part = int(COLOR.r * 8.0); }
void fragment() {
	vec3 c; float r = .85, s = .3;
	if (part == 0) c = suit;
	else if (part == 1) c = trim;
	else if (part == 2) { c = vec3(.045, .042, .05); r = .42; s = .5; }
	else if (part == 3) { c = skin; r = .62; }
	else if (part == 4) { c = hair; r = .55; }
	else if (part == 5) { c = vec3(.012, .008, .008); r = .12; s = .6; }
	else if (part == 6) { c = vec3(.9); r = .4; }
	else { c = mix(skin, vec3(.80, .16, .13), .55); r = .7; }
	vec3 n = normalize(mat3(INV_VIEW_MATRIX) * NORMAL), v = normalize(mat3(INV_VIEW_MATRIX) * VIEW); float k = length(lit.xyz); vec3 l = lit.xyz / max(k, 1e-4); float ao = COLOR.g;
	float d = clamp((dot(n, l) + .35) / 1.35, 0.0, 1.0); d *= d; float rim = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 3.0) * .25; vec3 h = normalize(l + v); float sh = 2.0 / max(r * r, .02); float g = pow(clamp(dot(n, h), 0.0, 1.0), sh) * (sh + 2.0) * .02 * s;
	vec3 white = in_white.rgb * in_white.a, red = in_red.rgb * in_red.a; float up = .72 + .28 * n.y;
	vec3 e = white * (k * d + lit.w * up) + red * (.10 + .06 * n.y) + in_glow.rgb * in_glow.a * .015 + vec3(.004, .005, .007);
	if (part == 3 || part == 7) e += white * vec3(.10, .02, .01) * k * (1.0 - d) * .5;          // skin lets a little light through
	ALBEDO = c; ROUGHNESS = r; SPECULAR = s; AO = ao; EMISSION = (e * c + white * (g * k + rim * lit.w * c)) * mix(ao, 1.0, .15);
	if (part == 6) EMISSION += white * .10;
}
