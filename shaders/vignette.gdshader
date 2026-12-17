shader_type canvas_item;
uniform float strength = 0.45;
uniform vec4 tint : source_color = vec4(0.2, 0.08, 0.05, 1.0);
void fragment() {
	vec2 uv = UV - 0.5;
	float v = smoothstep(0.35, 0.85, length(uv * vec2(1.3, 1.0)));
	COLOR = vec4(tint.rgb, v * strength);
}
