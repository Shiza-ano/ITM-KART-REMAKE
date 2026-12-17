// Chão do deserto: areia em 2 escalas, manchas e pedrinhas. posterize > 0 = estilo toon.
shader_type spatial;
uniform vec4 sand_a : source_color;
uniform vec4 sand_b : source_color;
uniform vec4 sand_c : source_color;
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform float detail = 1.0;
uniform float posterize = 0.0;
varying vec3 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float big = texture(noise_tex, wpos.xz * 0.004).r;
	float mid = texture(noise_tex, wpos.xz * 0.03 + 0.5).r;
	float fine = texture(noise_tex, wpos.xz * 0.9).r;
	vec3 c = mix(sand_a.rgb, sand_b.rgb, smoothstep(0.3, 0.7, big));
	c = mix(c, sand_c.rgb, smoothstep(0.62, 0.72, mid) * 0.7);
	if (posterize > 0.5) {
		c = mix(sand_a.rgb, sand_b.rgb, step(0.5, big));
		c = mix(c, sand_c.rgb, step(0.66, mid));
	} else {
		c *= 0.9 + 0.2 * fine * detail;
	}
	ALBEDO = c;
	ROUGHNESS = 0.95;
}
