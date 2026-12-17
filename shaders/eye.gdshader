// Olho: íris com anel escuro e estrias, pupila, esclera quente. A direção do olhar é o +Y local da esfera.
shader_type spatial;
uniform vec4 iris_color : source_color = vec4(0.35, 0.22, 0.12, 1.0);
uniform vec4 sclera : source_color = vec4(0.97, 0.95, 0.92, 1.0);
uniform float iris_size = 0.52;   // ângulo (rad) do raio da íris
uniform float pupil_size = 0.42;  // fração da íris
varying vec3 lp;
void vertex() { lp = normalize(VERTEX); }
void fragment() {
	float a = acos(clamp(lp.y, -1.0, 1.0));
	float t = a / iris_size;
	float ang = atan(lp.x, lp.z);
	float streak = 0.85 + 0.15 * sin(ang * 23.0) * sin(ang * 7.0 + 1.3);
	vec3 iris = iris_color.rgb * mix(1.35, 0.7, smoothstep(0.2, 1.0, t)) * streak;
	iris = mix(iris, iris_color.rgb * 0.25, smoothstep(0.82, 1.0, t));   // anel escuro
	vec3 c = mix(iris, sclera.rgb * mix(1.0, 0.82, smoothstep(0.9, 2.6, a)), smoothstep(0.98, 1.04, t));
	c = mix(vec3(0.01), c, smoothstep(pupil_size - 0.04, pupil_size + 0.02, t));
	ALBEDO = c;
	ROUGHNESS = 0.06;
	SPECULAR = 0.7;
	CLEARCOAT = 1.0;
	CLEARCOAT_ROUGHNESS = 0.02;
}
