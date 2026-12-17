// Contorno por casca invertida (next_pass).
shader_type spatial;
render_mode unshaded, cull_front, depth_draw_opaque;
uniform vec4 color : source_color = vec4(0.07, 0.05, 0.1, 1.0);
uniform float grow = 0.012;
void vertex() { VERTEX += NORMAL * grow; }
void fragment() { ALBEDO = color.rgb; }
