extends Node3D
## Galeria dos modelos de teste: roda à volta, troca de modelo, zoom.
## Teclas: ←/→ (ou A/D) modelo, arrastar com o rato para rodar, roda do rato para zoom, Espaço pára a rotação, Esc sai.

const MatLib := preload("res://scripts/core/mat_lib.gd")
const ITEMS := [
	{"nome": "Kuma", "info": "Mítico · peluche do Paulo, de quimono e faixa preta", "glb": ["res://art/chars/kuma.glb"]},
	{"nome": "Dino", "info": "Lendário · a mascote do ITM, de boné e óculos de sol", "glb": ["res://art/chars/dino.glb"]},
	{"nome": "Gavião", "info": "Épico · olho afiado e aura de bancada", "glb": ["res://art/chars/gaviao.glb"]},
	{"nome": "Coxinha", "info": "Super Raro · panadinha por fora, catupiry por dentro", "glb": ["res://art/chars/coxinha.glb"]},
	{"nome": "Cria do Rio", "info": "Super Raro · base humana · chinelo e fio de ouro", "glb": ["res://art/chars/cria.glb"]},
	{"nome": "Barco Rabelo + Kuma", "info": "Porto · Comum · barco do Douro: pesado e forte", "glb": ["res://art/karts/rabelo.glb", "res://art/chars/kuma_rabelo.glb"]},
	{"nome": "Banana + Cria do Rio", "info": "Brasil · Raro · ágil e leve", "glb": ["res://art/karts/banana.glb", "res://art/chars/cria_banana.glb"]},
	{"nome": "Nave Hover + Gavião", "info": "Riviera do Futuro · Lendário · vira como ninguém", "glb": ["res://art/karts/nave.glb", "res://art/chars/gaviao_nave.glb"]},
]
# os .glb ficam referenciados para o exportador os incluir no .exe
const _PRELOAD := [preload("res://art/chars/kuma.glb"), preload("res://art/chars/dino.glb"), preload("res://art/chars/gaviao.glb"),
	preload("res://art/chars/coxinha.glb"), preload("res://art/chars/cria.glb"), preload("res://art/karts/rabelo.glb"),
	preload("res://art/chars/kuma_rabelo.glb"), preload("res://art/karts/banana.glb"), preload("res://art/chars/cria_banana.glb"),
	preload("res://art/karts/nave.glb"), preload("res://art/chars/gaviao_nave.glb")]

var idx := 0
var pivot := Node3D.new()
var holder: Node3D
var cam := Camera3D.new()
var yaw := 35.0
var pitch := -12.0
var dist := 3.0
var base_dist := 3.0
var center := Vector3.ZERO
var auto := true
var dragging := false
var lbl_name := Label.new()
var lbl_info := Label.new()
var lbl_count := Label.new()

func _ready() -> void:
	var env := Environment.new()
	var sky := Sky.new()
	var pm := PanoramaSkyMaterial.new()
	pm.panorama = load("res://art/hdri/kloofendal_48d_partly_cloudy_2k.hdr")
	sky.sky_material = pm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.ssao_enabled = true
	env.ssao_radius = 0.6
	env.ssil_enabled = true
	env.glow_enabled = true
	env.glow_intensity = 0.4
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.12
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-45, -35, 0)
	sun.light_energy = 1.5
	sun.light_color = Color("fff1de")
	sun.shadow_enabled = true
	sun.light_angular_distance = 1.5
	sun.directional_shadow_max_distance = 20.0
	add_child(sun)
	var plat := MeshInstance3D.new()
	var cyl := CylinderMesh.new()
	cyl.top_radius = 2.2
	cyl.bottom_radius = 2.35
	cyl.height = 0.18
	cyl.radial_segments = 96
	plat.mesh = cyl
	var pmat := StandardMaterial3D.new()
	pmat.albedo_color = Color("2b3a66")
	pmat.roughness = 0.45
	pmat.clearcoat_enabled = true
	plat.material_override = pmat
	plat.position.y = -0.09
	add_child(plat)
	var ring := MeshInstance3D.new()
	var tor := TorusMesh.new()
	tor.inner_radius = 2.17
	tor.outer_radius = 2.27
	ring.mesh = tor
	var rmat := StandardMaterial3D.new()
	rmat.albedo_color = Color("ffc93c")
	rmat.emission_enabled = true
	rmat.emission = Color("ffb020")
	rmat.emission_energy_multiplier = 1.5
	ring.material_override = rmat
	ring.position.y = 0.005
	add_child(ring)
	add_child(pivot)
	cam.fov = 35.0
	add_child(cam)
	cam.current = true
	_build_ui()
	var start := 0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--item="): start = int(a.get_slice("=", 1))
	_show(start)

func _build_ui() -> void:
	var ui := CanvasLayer.new()
	add_child(ui)
	var font: Font = load("res://assets/fonts/LilitaOne-Regular.ttf")
	for l in [lbl_name, lbl_info, lbl_count]:
		l.add_theme_font_override("font", font)
		l.add_theme_color_override("font_outline_color", Color("1b1430"))
		ui.add_child(l)
	lbl_name.add_theme_font_size_override("font_size", 72)
	lbl_name.add_theme_color_override("font_color", Color("ffc93c"))
	lbl_name.add_theme_constant_override("outline_size", 18)
	lbl_name.position = Vector2(60, 40)
	lbl_info.add_theme_font_size_override("font_size", 34)
	lbl_info.add_theme_constant_override("outline_size", 10)
	lbl_info.position = Vector2(64, 135)
	lbl_count.add_theme_font_size_override("font_size", 28)
	lbl_count.add_theme_constant_override("outline_size", 8)
	lbl_count.text = "← / →  trocar   ·   arrastar  rodar   ·   roda do rato  zoom   ·   Espaço  parar   ·   Esc  sair"
	lbl_count.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	lbl_count.position = Vector2(64, 1010)
	for d in [-1, 1]:
		var b := Button.new()
		b.text = "‹" if d < 0 else "›"
		b.add_theme_font_override("font", font)
		b.add_theme_font_size_override("font_size", 90)
		b.flat = true
		b.position = Vector2(40 if d < 0 else 1800, 470)
		b.pressed.connect(func(): _show(idx + d))
		ui.add_child(b)

func _show(i: int) -> void:
	idx = posmod(i, ITEMS.size())
	if holder:
		holder.queue_free()
	holder = Node3D.new()
	pivot.add_child(holder)
	var it: Dictionary = ITEMS[idx]
	for p in it["glb"]:
		MatLib.load_faces(p)
		var inst := (load(p) as PackedScene).instantiate() as Node3D
		holder.add_child(inst)
		MatLib.apply(inst)
	var bb := _aabb(holder, Transform3D.IDENTITY)
	center = bb.get_center()
	base_dist = bb.size.length() * 1.9 + 0.8
	dist = base_dist
	lbl_name.text = it["nome"]
	lbl_info.text = "%s   (%d/%d)" % [it["info"], idx + 1, ITEMS.size()]

func _aabb(n: Node, xf: Transform3D) -> AABB:
	var out := AABB()
	var has := false
	var t := xf
	if n is Node3D:
		t = xf * (n as Node3D).transform
	if n is MeshInstance3D:
		out = t * (n as MeshInstance3D).get_aabb()
		has = true
	for ch in n.get_children():
		var b := _aabb(ch, t)
		if b.size != Vector3.ZERO:
			out = b if not has else out.merge(b)
			has = true
	return out

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_RIGHT, KEY_D: _show(idx + 1)
			KEY_LEFT, KEY_A: _show(idx - 1)
			KEY_SPACE: auto = not auto
			KEY_ESCAPE: get_tree().quit()
	elif e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			dragging = e.pressed
			if e.pressed: auto = false
		elif e.button_index == MOUSE_BUTTON_WHEEL_UP:
			dist = maxf(base_dist * 0.35, dist * 0.9)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			dist = minf(base_dist * 2.0, dist * 1.1)
	elif e is InputEventMouseMotion and dragging:
		yaw -= e.relative.x * 0.35
		pitch = clampf(pitch - e.relative.y * 0.25, -60.0, 10.0)

func _process(delta: float) -> void:
	if auto:
		yaw += delta * 18.0
	var dir := Vector3(sin(deg_to_rad(yaw)) * cos(deg_to_rad(pitch)), -sin(deg_to_rad(pitch)), -cos(deg_to_rad(yaw)) * cos(deg_to_rad(pitch)))
	cam.look_at_from_position(center + dir * dist, center, Vector3.UP)
