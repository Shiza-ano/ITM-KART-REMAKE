// Cara pintada (estilo jogo): olhos gráficos, pupilas, brilhos, sobrancelhas, boca e bochechas desenhados por
// formas 2D projetadas da frente da cabeça. A expressão muda só com uniforms (não precisa de outra textura).
// Coordenadas da cara: u para a direita do ecrã (vista de frente), v para cima, em metros a partir do centro da cabeça.
shader_type spatial;
render_mode diffuse_lambert_wrap;

uniform vec4 base_color : source_color = vec4(0.9, 0.6, 0.4, 1.0);
uniform float roughness = 0.7;
uniform vec3 head_c = vec3(0.0, 1.0, 0.0);   // centro da cabeça (espaço do modelo)
uniform vec3 head_fwd = vec3(0.0, 0.0, -1.0);
uniform vec3 head_up = vec3(0.0, 1.0, 0.0);
// olhos: x = afastamento, y = altura, z = largura, w = altura do olho
uniform vec4 eye = vec4(0.075, 0.0, 0.045, 0.055);
uniform int eye_style = 0;        // 0 = branco com pupila, 1 = preto sólido (botão), 2 = feliz (arco ^ ^)
uniform float lid_angle = 0.0;    // > 0 corta o olho de cima, inclinado para o nariz (zangado/determinado)
uniform float lid_cut = 1.0;      // 1 = aberto; 0.3 = quase fechado
uniform vec2 look = vec2(0.0, 0.0);
uniform float pupil = 0.55;       // tamanho da pupila (fração do olho)
uniform vec4 iris_color : source_color = vec4(0.12, 0.07, 0.05, 1.0);
uniform vec4 line_color : source_color = vec4(0.09, 0.05, 0.05, 1.0);
// sobrancelhas: x = altura acima do olho, y = inclinação (+ zangado), z = grossura, w = 0 desliga
uniform vec4 brow = vec4(0.06, 0.35, 0.012, 1.0);
uniform vec4 brow_color : source_color = vec4(0.12, 0.07, 0.05, 1.0);
// boca: x = altura, y = largura, z = abertura (0 = linha), w = canto torto (sorriso de lado)
uniform vec4 mouth = vec4(-0.1, 0.05, 0.03, 0.0);
uniform int mouth_style = 0;      // 0 = aberta com dentes e língua, 1 = linha (sorriso), 2 = nada
uniform vec4 mouth_color : source_color = vec4(0.45, 0.08, 0.12, 1.0);
uniform vec4 blush = vec4(0.11, -0.05, 0.03, 0.0);   // x, y, raio, intensidade
uniform float face_on = 1.0;

varying vec3 mpos;

float sd_ellipse(vec2 p, vec2 r) {
	float k0 = length(p / r);
	float k1 = length(p / (r * r));
	return k0 * (k0 - 1.0) / max(k1, 1e-5);
}
float sd_seg(vec2 p, vec2 a, vec2 b, float r) {
	vec2 pa = p - a, ba = b - a;
	float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
	return length(pa - ba * h) - r;
}
float fill(float d) { float w = fwidth(d) * 0.8 + 1e-5; return 1.0 - smoothstep(-w, w, d); }

void vertex() { mpos = VERTEX; }

void fragment() {
	vec3 c = base_color.rgb * COLOR.rgb;
	vec3 p = mpos - head_c;
	vec3 right = normalize(cross(head_fwd, head_up));
	float front = dot(p, head_fwd);
	vec2 q = vec2(dot(p, right), dot(p, head_up));
	float on = face_on * step(0.0, front);
	// bochechas
	if (blush.w > 0.0) {
		for (int s = -1; s <= 1; s += 2) {
			float d = length(q - vec2(float(s) * blush.x, blush.y)) - blush.z;
			c = mix(c, vec3(1.0, 0.45, 0.5), blush.w * (1.0 - smoothstep(-blush.z * 0.6, 0.0, d)) * on);
		}
	}
	// olhos
	for (int s = -1; s <= 1; s += 2) {
		vec2 e = q - vec2(float(s) * eye.x, eye.y);
		e.x *= float(s);   // espelha: o lado do nariz fica sempre em x < 0
		vec2 r = eye.zw;
		float d = sd_ellipse(e, r);
		// pálpebra: semi-plano inclinado que corta o olho por cima
		float lid = dot(e - vec2(0.0, r.y * (2.0 * lid_cut - 1.0)), normalize(vec2(sin(lid_angle), cos(lid_angle))));
		d = max(d, lid);
		if (eye_style == 2) {
			// olho feliz: arco ^ grosso
			float a = abs(length(e - vec2(0.0, -r.y * 0.6)) - r.y * 0.85) - r.x * 0.22;
			a = max(a, -(e.y + r.y * 0.1));
			c = mix(c, line_color.rgb, fill(a) * on);
			continue;
		}
		float outline = d - r.x * 0.16;
		c = mix(c, line_color.rgb, fill(outline) * on);
		vec3 inner = eye_style == 1 ? vec3(0.03, 0.02, 0.03) : vec3(0.98, 0.97, 0.95);
		c = mix(c, inner, fill(d) * on);
		if (eye_style == 0) {
			vec2 pc = e - vec2(look.x * float(s), look.y) * r;
			float dp = sd_ellipse(pc, r * vec2(pupil * 0.82, pupil));
			c = mix(c, iris_color.rgb, fill(max(dp, d)) * on);
			float dk = sd_ellipse(pc, r * vec2(pupil * 0.45, pupil * 0.55));
			c = mix(c, iris_color.rgb * 0.25, fill(max(dk, d)) * on);
		}
		// brilhos
		vec2 hl = e - vec2(r.x * 0.28 * float(s), r.y * 0.32);
		c = mix(c, vec3(1.0), fill(max(length(hl) - r.x * 0.26, d)) * on);
		c = mix(c, vec3(1.0), fill(max(length(e - vec2(-r.x * 0.25 * float(s), -r.y * 0.3)) - r.x * 0.11, d)) * on);
		// sobrancelha
		if (brow.w > 0.0) {
			float hy = eye.y + r.y + brow.x;
			vec2 a = vec2(-r.x * 1.05, hy - brow.y * r.x * 0.9);
			vec2 b = vec2(r.x * 1.15, hy + brow.y * r.x * 0.4);
			vec2 eb = q - vec2(float(s) * eye.x, 0.0);
			eb.x *= float(s);
			c = mix(c, brow_color.rgb, fill(sd_seg(eb, a, b, brow.z)) * on);
		}
	}
	// boca
	if (mouth_style != 2) {
		vec2 m = q - vec2(0.0, mouth.x);
		m.y -= m.x * mouth.w;   // canto torto
		float bend = 2.2 / max(mouth.y, 0.001);
		if (mouth_style == 1) {
			float arc = abs(m.y - (m.x * m.x * bend * 0.5) + mouth.y * 0.15) - 0.006;
			arc = max(arc, abs(m.x) - mouth.y);
			c = mix(c, line_color.rgb, fill(arc) * on);
		} else {
			// D aberto: em cima reto (ligeiramente curvo), em baixo redondo
			float top = (m.x * m.x * bend * 0.25) - m.y;
			float shape = max(sd_ellipse(m - vec2(0.0, 0.0), vec2(mouth.y, mouth.z)), -top);
			float ol = shape - 0.006;
			c = mix(c, line_color.rgb, fill(ol) * on);
			c = mix(c, mouth_color.rgb, fill(shape) * on);
			float topline = m.x * m.x * bend * 0.25;
			float teeth = max(shape, (topline - mouth.z * 0.38) - m.y);
			c = mix(c, vec3(0.98, 0.96, 0.92), fill(teeth) * on);
			float tongue = max(shape, sd_ellipse(m - vec2(0.0, -mouth.z * 0.85), vec2(mouth.y * 0.55, mouth.z * 0.5)));
			c = mix(c, vec3(1.0, 0.45, 0.52), fill(tongue) * on);
		}
	}
	ALBEDO = c;
	ROUGHNESS = roughness;
	SPECULAR = 0.35;
	RIM = 0.35;
	RIM_TINT = 0.4;
}
