// Toon com 3 faixas, brilho duro e luz de contorno (direção B).
shader_type spatial;
uniform vec4 albedo : source_color = vec4(1.0);
uniform vec4 shade_tint : source_color = vec4(0.42, 0.38, 0.62, 1.0);
uniform float rim_strength = 0.45;
uniform float spec_size = 0.06;
uniform float emission_strength = 0.0;
uniform float steps_soft = 0.03;

void fragment() {
	ALBEDO = albedo.rgb;
	ROUGHNESS = 0.7;
	EMISSION = albedo.rgb * emission_strength;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	float sh = smoothstep(0.45, 0.55, ATTENUATION);
	float lit = smoothstep(0.0, steps_soft, ndl) * sh;
	float hi = smoothstep(0.55, 0.55 + steps_soft, ndl) * sh;
	vec3 band = mix(shade_tint.rgb, vec3(1.0), lit) + hi * 0.10;
	DIFFUSE_LIGHT += band * LIGHT_COLOR / PI;
	float rim = smoothstep(0.62, 0.66, 1.0 - dot(NORMAL, VIEW)) * lit;
	float spec = step(1.0 - spec_size, dot(reflect(-LIGHT, NORMAL), VIEW)) * lit;
	SPECULAR_LIGHT += (rim * rim_strength + spec * 0.6) * LIGHT_COLOR / PI;
}
