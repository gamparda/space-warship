// A ball in space, traced per pixel: exact edge and height at any distance, whatever the depth range of the camera. Units: its own radius.
uniform vec3 at = vec3(0., 0., -10.);      // centre, seen from our ship
uniform float inv_r = 1e-6;                // 1 / radius, m
uniform mat3 spin = mat3(1.);              // world -> its own axes: x prime meridian, y north, z = 90 degrees west
uniform vec3 sun = vec3(1., 0., 0.);       // unit vectors to the light, and its colour
uniform vec3 light = vec3(1.);
uniform vec3 sun2 = vec3(0., 1., 0.);
uniform vec3 light2 = vec3(0.);
uniform vec3 air = vec3(0.);               // colour of the atmosphere
uniform float thick = 0.;                  // its height
uniform vec2 ring = vec2(0.);              // inner and outer radius
uniform vec3 ring_col = vec3(.8, .72, .58);
uniform float seed = 1.;
varying vec3 ray; varying vec3 mid; varying float grow;
float h1(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float vn(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
	return mix(mix(mix(h1(i), h1(i + vec3(1, 0, 0)), f.x), mix(h1(i + vec3(0, 1, 0)), h1(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(h1(i + vec3(0, 0, 1)), h1(i + vec3(1, 0, 1)), f.x), mix(h1(i + vec3(0, 1, 1)), h1(i + vec3(1)), f.x), f.y), f.z); }
const mat3 TURN = mat3(vec3(0., .8, .6), vec3(-.8, .36, -.48), vec3(-.6, -.48, .64));
float fbm(vec3 p, int n) {
#ifdef LITE
	n = min(n, 4);
#endif
	float s = 0., a = .5; for (int i = 0; i < n; i++) { s += a * vn(p); p = TURN * p * 2.03 + 1.7; a *= .5; } return s; }
void vertex() {
	mid = at - CAMERA_POSITION_WORLD * inv_r; float d = length(mid), px = 2. / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y); grow = max(1., d * px * 1.4);      // never smaller than a pixel or two
	float k = max(max(1.012 + thick * 1.6, ring.y * 1.01), 1.02) * grow;
	ray = mid + VERTEX * 2.04 * k; vec4 p = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX) * ray, 1.); p.z = p.w * 1e-9; POSITION = p;
}
