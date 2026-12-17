// Céu com gradiente, sol e nuvens projetadas. cloud_toon = 1 dá nuvens de bordas duras.
shader_type sky;
uniform vec3 top_color : source_color;
uniform vec3 horizon_color : source_color;
uniform vec3 ground_color : source_color;
uniform vec3 cloud_lit : source_color;
uniform vec3 cloud_shade : source_color;
uniform float cloud_cover = 0.5;
uniform float cloud_toon = 0.0;
uniform float sun_size = 900.0;
uniform float cloud_scale = 0.22;
uniform sampler2D cloud_noise : repeat_enable, filter_linear_mipmap;

void sky() {
	vec3 d = EYEDIR;
	float h = d.y;
	vec3 col = mix(horizon_color, top_color, pow(clamp(h, 0.0, 1.0), 0.5));
	if (h < 0.0) { col = mix(horizon_color, ground_color, clamp(-h * 5.0, 0.0, 1.0)); }
	float sd = max(dot(d, LIGHT0_DIRECTION), 0.0);
	col += LIGHT0_COLOR * (pow(sd, sun_size) * 12.0 + pow(sd, 6.0) * 0.18);
	if (h > 0.0) {
		vec2 p = d.xz / (h + 0.12) * cloud_scale;
		float n = texture(cloud_noise, p).r * 0.62 + texture(cloud_noise, p * 2.7 + 0.31).r * 0.38;
		float soft = mix(0.22, 0.015, cloud_toon);
		float c = smoothstep(1.0 - cloud_cover, 1.0 - cloud_cover + soft, n);
		float s = texture(cloud_noise, p + LIGHT0_DIRECTION.xz * 0.03).r * 0.62
			+ texture(cloud_noise, (p + LIGHT0_DIRECTION.xz * 0.03) * 2.7 + 0.31).r * 0.38;
		float shade = mix(smoothstep(0.0, 0.25, n - s + 0.08), step(0.0, n - s + 0.02), cloud_toon);
		vec3 cc = mix(cloud_shade, cloud_lit, shade);
		c *= smoothstep(0.0, 0.1, h);
		col = mix(col, cc, c);
	}
	COLOR = col;
}
