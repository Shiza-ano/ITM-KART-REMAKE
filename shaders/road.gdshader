// Estrada: asfalto com grão, fissuras, remendos e marcas (UV.x atravessa 0..1, UV.y = metros).
shader_type spatial;
uniform vec4 asphalt : source_color;
uniform vec4 asphalt2 : source_color;
uniform vec4 line_white : source_color;
uniform vec4 line_yellow : source_color;
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform float detail = 1.0;
uniform float posterize = 0.0;
varying vec3 wpos;

float band(float x, float a, float b) {
	float w = fwidth(x) * 1.2;
	return smoothstep(a - w, a + w, x) - smoothstep(b - w, b + w, x);
}

void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	float n = texture(noise_tex, wpos.xz * 0.025).r;
	float n2 = texture(noise_tex, wpos.xz * 0.7).r;
	float n3 = texture(noise_tex, wpos.xz * 3.1).r;
	vec3 c = mix(asphalt.rgb, asphalt2.rgb, smoothstep(0.35, 0.75, n) * detail);
	c *= mix(1.0, 0.82 + 0.36 * n2 * (0.6 + 0.4 * n3), detail);
	float cr = abs(texture(noise_tex, wpos.xz * 0.04 + vec2(3.1, 7.7)).r - 0.5);
	float crack = (1.0 - smoothstep(0.0, 0.012, cr)) * detail;
	c = mix(c, c * 0.45, crack * 0.85);
	float x = UV.x;
	float dash = step(0.45, fract(UV.y / 9.0));
	float m_white = band(x, 0.035, 0.055) + band(x, 0.945, 0.965)
		+ (band(x, 0.265, 0.278) + band(x, 0.722, 0.735)) * dash;
	float m_yellow = band(x, 0.486, 0.496) + band(x, 0.504, 0.514);
	float wear = mix(1.0, smoothstep(0.15, 0.6, n2), detail * 0.6);
	c = mix(c, line_white.rgb, clamp(m_white, 0.0, 1.0) * wear);
	c = mix(c, line_yellow.rgb, clamp(m_yellow, 0.0, 1.0) * wear);
	if (posterize > 0.5) { c = floor(c * 8.0 + 0.5) / 8.0; }
	ALBEDO = c;
	ROUGHNESS = mix(0.92, 0.7, m_white + m_yellow);
	SPECULAR = 0.3;
}
