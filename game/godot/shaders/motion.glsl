#[compute]
#version 450
// Motion blur, in two steps: first the fastest movement in every square of 16 points, then the smear along it.
// What the camera does by turning is taken out again (params.turn), so looking round stays sharp; `zoom` is the pull towards the middle in a warp.
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(set = 0, binding = 0) uniform sampler2D color_s;
layout(set = 0, binding = 1) uniform sampler2D vel_s;
layout(set = 0, binding = 2) uniform sampler2D depth_s;
layout(set = 0, binding = 3) uniform sampler2D tile_s;
layout(set = 0, binding = 4, rgba16f) uniform restrict writeonly image2D dst;
layout(push_constant, std430) uniform P { mat4 back; vec2 size; float shutter; float turn; float zoom; float top; float pass_; float dbg; } p;
vec2 speed(vec2 uv) {                                   // in parts of the picture, from the last picture to this one
	float d = textureLod(depth_s, uv, 0.0).r; vec4 q = p.back * vec4(uv * 2.0 - 1.0, d, 1.0); vec2 cam = uv - (q.xy / q.w * 0.5 + 0.5);
	vec2 v = -textureLod(vel_s, uv, 0.0).rg; if (d <= 0.0 || abs(v.x) > 0.9) v = cam;          // sky: only the camera moves
	v = (v - cam * (1.0 - p.turn)) * p.shutter; vec2 c = uv - 0.5; v += c * p.zoom * smoothstep(0.02, 0.5, length(c));
	float l = length(v * p.size); return l > p.top ? v * p.top / l : v;
}
void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy); ivec2 full = imageSize(dst); if (at.x >= full.x || at.y >= full.y) return;
	if (p.pass_ < 0.5) {
		vec2 best = vec2(0.0); float b = 0.0;
		for (int y = 0; y < 4; y++) for (int x = 0; x < 4; x++) { vec2 v = speed((vec2(at) * 16.0 + vec2(x, y) * 4.0 + 2.0) / p.size); float l = dot(v, v); if (l > b) { b = l; best = v; } }
		imageStore(dst, at, vec4(best, 0.0, 0.0)); return;
	}
	vec2 uv = (vec2(at) + 0.5) / p.size; vec4 c0 = textureLod(color_s, uv, 0.0); vec2 m = vec2(0.0); float b = 0.0; vec2 ts = 16.0 / p.size;
	float n = fract(52.9829189 * fract(dot(vec2(at), vec2(0.06711056, 0.00583715)))) - 0.5;
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 v = textureLod(tile_s, uv + (vec2(x, y) + n * 0.4) * ts, 0.0).xy; float l = dot(v, v); if (l > b) { b = l; m = v; } }
	if (p.dbg > 0.5) { imageStore(dst, at, vec4(abs(speed(uv)) * p.size * 0.1, 0.0, 1.0)); return; }
	if (length(m * p.size) < 0.8) { imageStore(dst, at, c0); return; }
	float d0 = textureLod(depth_s, uv, 0.0).r; float l0 = length(speed(uv) * p.size); vec4 sum = c0; float w = 1.0; const int N = 6;
	for (int i = -N; i <= N; i++) {
		if (i == 0) continue;
		vec2 o = m * (float(i) + n) / float(2 * N); vec2 q = clamp(uv + o, vec2(0.0), vec2(1.0)); float far = length(o * p.size);
		float d = textureLod(depth_s, q, 0.0).r; float l = length(speed(q) * p.size) * 0.5; float front = clamp((d - d0) / max(max(d, d0), 1e-9) * 8.0 + 0.5, 0.0, 1.0);          // reversed depth: nearer is greater
		float k = front * clamp(1.0 + l - far, 0.0, 1.0) + (1.0 - front) * clamp(1.0 + l0 * 0.5 - far, 0.0, 1.0); sum += vec4(min(textureLod(color_s, q, 0.0).rgb, vec3(24.0)), 1.0) * k * vec4(1.0, 1.0, 1.0, 1.0); w += k;
	}
	imageStore(dst, at, vec4(sum.rgb / w, c0.a));
}
