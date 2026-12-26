// Air runs out of a room: paper, dust and small things go with it, all to one place. Each instance: a number of its own, how fast, what (0 paper, 1 dust).
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_opaque;
uniform vec3 hole = vec3(0.0);          // in the world
uniform float pull = 0.0;
global uniform vec4 in_white; global uniform vec4 in_red;
varying flat vec4 own; varying float lit;
void vertex() {
	own = INSTANCE_CUSTOM; vec3 at = MODEL_MATRIX[3].xyz; float ph = fract(TIME * own.y + own.x * 9.7), e = ph * ph * ph; vec3 way = hole - at;
	vec3 side = normalize(cross(way, vec3(0.0, 1.0, .01))); at = at + way * e + (side * sin(ph * 9.0 + own.x * 30.0) + vec3(0.0, cos(ph * 7.0 + own.x * 50.0), 0.0)) * .35 * (1.0 - e) * ph;
	float a = TIME * (2.0 + 9.0 * ph) + own.x * 60.0, b = a * .7; mat3 r = mat3(vec3(cos(a), 0.0, sin(a)), vec3(0.0, 1.0, 0.0), vec3(-sin(a), 0.0, cos(a))) * mat3(vec3(1.0, 0.0, 0.0), vec3(0.0, cos(b), -sin(b)), vec3(0.0, sin(b), cos(b)));
	vec3 v = r * (VERTEX * (own.z > .5 ? vec3(.012, .012, 1.0) : vec3(.15, .21, 1.0))) * smoothstep(0.0, .06, ph) * smoothstep(1.0, .97, ph) * step(own.x, pull); lit = .55 + .45 * abs((r * vec3(0.0, 0.0, 1.0)).y); POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + v, 1.0);
}
void fragment() { ALBEDO = (in_white.rgb * in_white.a * .16 + in_red.rgb * in_red.a * .10 + .01) * lit * (own.z > .5 ? vec3(.6) : vec3(.88, .86, .80)); }
