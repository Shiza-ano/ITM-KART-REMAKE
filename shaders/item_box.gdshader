// Caixa de item: vidro iridescente.
shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_always;
uniform float alpha = 0.55;
uniform float glow = 1.6;
void fragment() {
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	vec3 wp = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 rb = 0.5 + 0.5 * cos(6.2831 * (vec3(0.0, 0.33, 0.67) + wp.y * 0.6 + f * 1.3 + TIME * 0.2));
	ALBEDO = rb;
	EMISSION = rb * glow * (0.35 + f);
	ROUGHNESS = 0.05;
	ALPHA = alpha + f * 0.4;
}
