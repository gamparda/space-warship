// The second half: needs band(r), colour and density of the rings, and skin(own normal, world normal, to the eye, size of a pixel, shine), the lit ground
void fragment() {
	vec3 D = normalize(ray), q = mid - D * dot(D, mid); float perp = length(q), b = dot(D, mid), foot = length(fwidth(D)) * max(b, 1e-3); vec4 o = vec4(0.); float t = 1e9;
	if (grow > 1.) { float lit = .5 + .5 * dot(sun, -D); o = vec4(vec3(.75, .72, .68) * light * (.15 + lit), smoothstep(grow, grow * .3, perp) * clamp(3. / grow, .10, 1.)); }
	else {
		float cover = clamp((1. - perp) / foot + .5, 0., 1.), z = sqrt(max(0., 1. - perp * perp));
		if (cover > 0.) {
			t = b - z; vec3 m = normalize(q * -1. - D * z); float shine; vec3 c = skin(spin * m, m, -D, foot / max(z, .08), shine);
			if (ring.y > 0.) { vec3 ax = vec3(spin[0].y, spin[1].y, spin[2].y); float dn = dot(sun, ax), h = -dot(m, ax) / dn; if (h > 0.) c *= 1. - .85 * band(length(m + sun * h)).a; }
			float noon = dot(m, sun), haze = pow(1. - z, 2.6); c = mix(c, air * light * smoothstep(-.18, .45, noon) * 1.1, clamp(haze * .85 + .06, 0., 1.) * step(1e-5, thick) * min(1., thick * 90.));
			c += air * light2 * haze * max(dot(m, sun2), 0.); c += vec3(.75, .25, .07) * light * exp(-pow((noon - .01) * 12., 2.)) * .10 * min(1., thick * 60.); o = vec4(c, cover);
		}
		if (thick > 0. && cover < 1. && b > 0.) {
			float h = (perp - 1.) / thick; vec3 m = normalize(-q); float noon = smoothstep(-.28, .4, dot(m, sun)); float a = exp(-max(h, 0.) * 5.) * step(h, 1.6) * noon * .85; vec3 g = mix(air, vec3(.9, .45, .2), .35 * (1. - noon)) * light * 1.0;
			a *= .9 * (1. - cover); float al = cover + a; o = vec4((o.rgb * cover + g * a) / max(al, 1e-4), al);
		}
		if (ring.y > 0.) {
			vec3 ax = vec3(spin[0].y, spin[1].y, spin[2].y); float dn = dot(D, ax), h = dot(mid, ax) / dn; vec3 p = D * h - mid; float r = length(p);
			if (h > 0. && h < t && r > ring.x * .98 && r < ring.y * 1.02) {
				vec4 g = band(r); float sh = dot(p, sun), miss = length(p - sun * sh); float dark = sh < 0. ? smoothstep(.985, 1.015, miss) : 1.; bool same = dot(sun, ax) * dn < 0.; g.rgb *= light * (.12 + .95 * dark * (same ? 1. : .45));
				o.rgb = mix(o.rgb * o.a, g.rgb, g.a) / max(1. - (1. - o.a) * (1. - g.a), 1e-4); o.a = 1. - (1. - o.a) * (1. - g.a);
			}
		}
	}
	ALBEDO = o.rgb; ALPHA = clamp(o.a, 0., 1.);
}
