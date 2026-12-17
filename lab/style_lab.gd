extends Node3D
## Laboratório de estilo (fase 1): a mesma pista simples, 1 kart e 1 piloto de teste,
## desenhados em 3 direções visuais. Uso: godot --path . res://lab/style_lab.tscn -- --style=a|b|c

const ROAD_W := 15.0
const STYLES := {
	"a": {
		"name": "Brinquedo Solar",
		"model": "res://art/proto/kart_piloto_a.glb",
		"sky_top": Color("2f8de4"), "sky_hor": Color("bfe6f5"), "sky_ground": Color("d9a77a"),
		"cloud_lit": Color("ffffff"), "cloud_shade": Color("a9bfd6"), "cloud_cover": 0.52, "cloud_toon": 0.0,
		"sun_rot": Vector3(-38, -150, 0), "sun_color": Color("fff1dc"), "sun_energy": 1.7, "sun_soft": 0.6,
		"amb": Color("bcd6f0"), "amb_energy": 0.9, "tonemap": Environment.TONE_MAPPER_AGX, "exposure": 1.05,
		"fog": Color("f3d2ae"), "fog_density": 0.0026, "fog_sky": 0.35, "sat": 1.18, "contrast": 1.05,
		"ssao": true, "ssil": true, "glow": 0.55, "dof": false,
		"asphalt": Color("4a4a50"), "asphalt2": Color("5d5a5a"), "line_w": Color("eeeeea"), "line_y": Color("f2c230"),
		"sand_a": Color("e2a46a"), "sand_b": Color("efbf86"), "sand_c": Color("c98a55"),
		"mesa_a": Color("c4683f"), "mesa_b": Color("e39a62"), "road_detail": 1.0, "posterize": 0.0,
		"material": "pbr", "outline": 0.0,
		"font": "res://assets/fonts/LilitaOne-Regular.ttf",
	},
	"b": {
		"name": "Cartoon Contorno",
		"model": "res://art/proto/kart_piloto_b.glb",
		"sky_top": Color("35b6ff"), "sky_hor": Color("b8f0ff"), "sky_ground": Color("ffcf7a"),
		"cloud_lit": Color("ffffff"), "cloud_shade": Color("b9c7f5"), "cloud_cover": 0.42, "cloud_toon": 1.0, "cloud_scale": 0.1,
		"sun_rot": Vector3(-48, -140, 0), "sun_color": Color("fffbe8"), "sun_energy": 1.25, "sun_soft": 0.0,
		"amb": Color("c7d4ff"), "amb_energy": 0.75, "tonemap": Environment.TONE_MAPPER_LINEAR, "exposure": 1.0,
		"fog": Color("c9eeff"), "fog_density": 0.0018, "fog_sky": 0.1, "sat": 1.3, "contrast": 1.08,
		"ssao": false, "ssil": false, "glow": 0.9, "dof": false,
		"asphalt": Color("57536b"), "asphalt2": Color("625e78"), "line_w": Color("ffffff"), "line_y": Color("ffd23f"),
		"sand_a": Color("ffb85c"), "sand_b": Color("ffcd7d"), "sand_c": Color("ef9a4c"),
		"mesa_a": Color("e8603c"), "mesa_b": Color("ff9a52"), "road_detail": 0.25, "posterize": 1.0,
		"material": "toon", "outline": 1.0,
		"font": "res://assets/fonts/Bangers-Regular.ttf",
	},
	"c": {
		"name": "Miniatura Dourada",
		"model": "res://art/proto/kart_piloto_c.glb",
		"sky_top": Color("6f8fc2"), "sky_hor": Color("ffc89a"), "sky_ground": Color("b98a6a"),
		"cloud_lit": Color("ffd9b8"), "cloud_shade": Color("b58aa0"), "cloud_cover": 0.42, "cloud_toon": 0.0,
		"sun_rot": Vector3(-14, -118, 0), "sun_color": Color("ffb36b"), "sun_energy": 2.1, "sun_soft": 1.2,
		"amb": Color("a6a7d6"), "amb_energy": 0.7, "tonemap": Environment.TONE_MAPPER_ACES, "exposure": 1.1,
		"fog": Color("f0a985"), "fog_density": 0.0042, "fog_sky": 0.55, "sat": 0.95, "contrast": 1.0,
		"ssao": true, "ssil": true, "glow": 0.75, "dof": true,
		"asphalt": Color("6a6068"), "asphalt2": Color("776c70"), "line_w": Color("f5eadb"), "line_y": Color("f2c46d"),
		"sand_a": Color("d99c6c"), "sand_b": Color("e8b688"), "sand_c": Color("b97d5b"),
		"mesa_a": Color("b0604a"), "mesa_b": Color("d98d66"), "road_detail": 0.7, "posterize": 0.0,
		"material": "clay", "outline": 0.0,
		"font": "res://assets/fonts/Fredoka-Variable.ttf",
	},
}

# Cores do kart e do piloto de teste em cada direção.
const PALETTES := {
	"a": {"paint": "e8402a", "paint2": "ffc93c", "rubber": "1d1d22", "rim": "d8dbe2", "metal": "a9adb5",
		"seat": "2a2b30", "skin": "d99a74", "eye_white": "ffffff", "pupil": "141018", "cap": "ff7a1a",
		"jacket": "2f6fe0", "glove": "f5f5f5", "pants": "2b2f3a", "hair": "2a1a12", "accent": "ffd23f",
		"light": "fff3c2", "mouth": "6b1a24"},
	"b": {"paint": "ff3b30", "paint2": "ffd23f", "rubber": "2a2438", "rim": "f2f4ff", "metal": "b7bdd6",
		"seat": "3a3350", "skin": "f0a67a", "eye_white": "ffffff", "pupil": "1a1026", "cap": "ff8a00",
		"jacket": "2d7dff", "glove": "ffffff", "pants": "3a3350", "hair": "3b2216", "accent": "7cff4f",
		"light": "fff6b0", "mouth": "a0203a"},
	"c": {"paint": "c8553d", "paint2": "f2d0a4", "rubber": "3d3b40", "rim": "e8c872", "metal": "a89f96",
		"seat": "4a4248", "skin": "e2a882", "eye_white": "fff8ee", "pupil": "2a2026", "cap": "f4a259",
		"jacket": "5b8e7d", "glove": "fff6e5", "pants": "4a4f63", "hair": "4a3428", "accent": "f4e285",
		"light": "ffe8b0", "mouth": "8a3a3a"},
}

var S: Dictionary
var style_id := "a"
var shot := "jogo"
var noise_tex: NoiseTexture2D
var normal_tex: NoiseTexture2D
var curve := Curve3D.new()
var _mat_cache := {}
var _spin: Array[Node3D] = []


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--style="):
			style_id = a.get_slice("=", 1)
		if a.begins_with("--shot="):
			shot = a.get_slice("=", 1)
	S = STYLES[style_id]
	print("[ITM] estilo ", style_id, " = ", S.name)
	noise_tex = _noise(512, 0.012, false)
	normal_tex = _noise(256, 0.08, true)
	_build_environment()
	_build_track()
	_build_scenery()
	_build_kart()
	_build_hud()


func _process(delta: float) -> void:
	for n in _spin:
		n.rotate_y(delta * 1.5)


# ---------------------------------------------------------------- ambiente
func _noise(size: int, freq: float, as_normal: bool) -> NoiseTexture2D:
	var fn := FastNoiseLite.new()
	fn.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	fn.frequency = freq
	fn.fractal_octaves = 4
	var t := NoiseTexture2D.new()
	t.width = size
	t.height = size
	t.seamless = true
	t.noise = fn
	if as_normal:
		t.as_normal_map = true
		t.bump_strength = 6.0
	return t


func _build_environment() -> void:
	var sky_mat := ShaderMaterial.new()
	sky_mat.shader = load("res://shaders/sky.gdshader")
	sky_mat.set_shader_parameter("top_color", S.sky_top)
	sky_mat.set_shader_parameter("horizon_color", S.sky_hor)
	sky_mat.set_shader_parameter("ground_color", S.sky_ground)
	sky_mat.set_shader_parameter("cloud_lit", S.cloud_lit)
	sky_mat.set_shader_parameter("cloud_shade", S.cloud_shade)
	sky_mat.set_shader_parameter("cloud_cover", S.cloud_cover)
	sky_mat.set_shader_parameter("cloud_toon", S.cloud_toon)
	sky_mat.set_shader_parameter("cloud_noise", noise_tex)
	sky_mat.set_shader_parameter("cloud_scale", S.get("cloud_scale", 0.22))
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = sky_mat
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = S.amb
	env.ambient_light_energy = S.amb_energy
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = S.tonemap
	env.tonemap_exposure = S.exposure
	env.ssao_enabled = S.ssao
	env.ssao_radius = 1.2
	env.ssao_intensity = 1.6
	env.ssil_enabled = S.ssil
	env.glow_enabled = true
	env.glow_intensity = S.glow
	env.glow_bloom = 0.04
	env.glow_hdr_threshold = 1.0
	env.fog_enabled = true
	env.fog_light_color = S.fog
	env.fog_density = S.fog_density
	env.fog_sky_affect = S.fog_sky
	env.fog_aerial_perspective = 0.4
	env.adjustment_enabled = true
	env.adjustment_saturation = S.sat
	env.adjustment_contrast = S.contrast
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = S.sun_rot
	sun.light_color = S.sun_color
	sun.light_energy = S.sun_energy
	sun.shadow_enabled = true
	sun.light_angular_distance = S.sun_soft
	sun.directional_shadow_max_distance = 120.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	add_child(sun)


# ---------------------------------------------------------------- materiais
func _style_mat(key: String) -> Material:
	if _mat_cache.has(key):
		return _mat_cache[key]
	var col := Color(PALETTES[style_id].get(key, "ff00ff"))
	var m: Material
	match S.material:
		"toon":
			var sm := ShaderMaterial.new()
			sm.shader = load("res://shaders/toon.gdshader")
			sm.set_shader_parameter("albedo", col)
			sm.set_shader_parameter("emission_strength", 2.5 if key == "light" else 0.0)
			if key in ["pupil", "mouth"]:
				sm.set_shader_parameter("rim_strength", 0.0)
				sm.set_shader_parameter("shade_tint", Color(0.8, 0.8, 0.9))
			if key not in ["pupil", "eye_white", "mouth", "light"]:
				sm.next_pass = _outline_mat(0.014)
			m = sm
		"clay":
			var c := StandardMaterial3D.new()
			c.albedo_color = col
			c.roughness = 0.92 if key not in ["eye_white", "pupil", "light"] else 0.25
			c.normal_enabled = true
			c.normal_texture = normal_tex
			c.normal_scale = 0.35
			c.uv1_triplanar = true
			c.uv1_scale = Vector3(3, 3, 3)
			c.rim_enabled = true
			c.rim = 0.25
			c.rim_tint = 0.6
			if key == "rim":
				c.metallic = 0.4
				c.roughness = 0.55
			if key == "skin":
				c.subsurf_scatter_enabled = true
				c.subsurf_scatter_strength = 0.35
			if key == "light":
				c.emission_enabled = true
				c.emission = col
				c.emission_energy_multiplier = 2.5
			m = c
		_:
			var p := StandardMaterial3D.new()
			p.albedo_color = col
			p.roughness = 0.5
			match key:
				"paint", "paint2", "cap":
					p.roughness = 0.32
					p.clearcoat_enabled = true
					p.clearcoat = 0.7
					p.clearcoat_roughness = 0.15
				"rubber":
					p.roughness = 0.88
					p.normal_enabled = true
					p.normal_texture = normal_tex
					p.normal_scale = 0.3
					p.uv1_triplanar = true
					p.uv1_scale = Vector3(6, 6, 6)
				"rim", "metal":
					p.metallic = 1.0
					p.roughness = 0.22
				"skin":
					p.roughness = 0.55
					p.subsurf_scatter_enabled = true
					p.subsurf_scatter_strength = 0.3
					p.rim_enabled = true
					p.rim = 0.3
				"eye_white", "pupil":
					p.roughness = 0.08
					p.clearcoat_enabled = true
					p.clearcoat = 1.0
				"jacket", "pants":
					p.roughness = 0.75
					p.rim_enabled = true
					p.rim = 0.25
				"light":
					p.emission_enabled = true
					p.emission = col
					p.emission_energy_multiplier = 3.0
			m = p
	_mat_cache[key] = m
	return m


func _outline_mat(grow: float) -> ShaderMaterial:
	var o := ShaderMaterial.new()
	o.shader = load("res://shaders/outline.gdshader")
	o.set_shader_parameter("grow", grow)
	return o


func _env_mat(col: Color, rough := 0.9, outline_grow := 0.0) -> Material:
	if S.material == "toon":
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/toon.gdshader")
		sm.set_shader_parameter("albedo", col)
		sm.set_shader_parameter("rim_strength", 0.15)
		if outline_grow > 0.0:
			sm.next_pass = _outline_mat(outline_grow)
		return sm
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = rough
	if S.material == "clay" or S.road_detail > 0.9:
		m.normal_enabled = true
		m.normal_texture = normal_tex
		m.normal_scale = 0.5
		m.uv1_triplanar = true
		m.uv1_scale = Vector3(0.6, 0.6, 0.6)
	return m


# ---------------------------------------------------------------- pista
func _build_track() -> void:
	var pts := [Vector3(0, 0, 60), Vector3(0, 0, -40), Vector3(-15, 0, -110), Vector3(-75, 0, -140),
		Vector3(-140, 0, -95), Vector3(-150, 0, 0), Vector3(-120, 0, 80), Vector3(-55, 0, 120)]
	for i in pts.size():
		var prev: Vector3 = pts[(i - 1 + pts.size()) % pts.size()]
		var nxt: Vector3 = pts[(i + 1) % pts.size()]
		var tan := (nxt - prev) * 0.22
		curve.add_point(pts[i], -tan, tan)
	curve.add_point(pts[0], -(pts[1] - pts[pts.size() - 1]) * 0.22, Vector3.ZERO)
	curve.bake_interval = 1.0

	var road_mat := ShaderMaterial.new()
	road_mat.shader = load("res://shaders/road.gdshader")
	road_mat.set_shader_parameter("asphalt", S.asphalt)
	road_mat.set_shader_parameter("asphalt2", S.asphalt2)
	road_mat.set_shader_parameter("line_white", S.line_w)
	road_mat.set_shader_parameter("line_yellow", S.line_y)
	road_mat.set_shader_parameter("noise_tex", noise_tex)
	road_mat.set_shader_parameter("detail", S.road_detail)
	road_mat.set_shader_parameter("posterize", S.posterize)
	_ribbon(-ROAD_W * 0.5, ROAD_W * 0.5, 0.03, 0.03, road_mat, true)
	# bermas e rails
	var shoulder := _env_mat(S.asphalt.lightened(0.18), 0.95)
	_ribbon(-ROAD_W * 0.5 - 1.4, -ROAD_W * 0.5, 0.025, 0.025, shoulder, false)
	_ribbon(ROAD_W * 0.5, ROAD_W * 0.5 + 1.4, 0.025, 0.025, shoulder, false)
	var rail := StandardMaterial3D.new()
	rail.albedo_color = Color("c9ccd2") if S.material != "clay" else Color("d8c7b0")
	rail.metallic = 0.8 if S.material == "pbr" else 0.1
	rail.roughness = 0.35
	var rail_m: Material = rail if S.material != "toon" else _env_mat(Color("e7ecff"), 0.5, 0.03)
	for side in [-1.0, 1.0]:
		var x0: float = side * (ROAD_W * 0.5 + 1.6)
		_wall(x0, 0.55, 0.95, rail_m)
		_posts(x0, rail_m)

	var ground := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(1400, 1400)
	ground.mesh = pm
	var gm := ShaderMaterial.new()
	gm.shader = load("res://shaders/ground.gdshader")
	gm.set_shader_parameter("sand_a", S.sand_a)
	gm.set_shader_parameter("sand_b", S.sand_b)
	gm.set_shader_parameter("sand_c", S.sand_c)
	gm.set_shader_parameter("noise_tex", noise_tex)
	gm.set_shader_parameter("posterize", S.posterize)
	ground.material_override = gm
	add_child(ground)


func _frame_at(d: float) -> Transform3D:
	var L := curve.get_baked_length()
	d = fposmod(d, L)
	var p := curve.sample_baked(d, true)
	var q := curve.sample_baked(fposmod(d + 1.0, L), true)
	var fwd := (q - p).normalized()
	var right := fwd.cross(Vector3.UP).normalized()
	return Transform3D(Basis(right, Vector3.UP, -fwd), p)


func _ribbon(a: float, b: float, ya: float, yb: float, mat: Material, uv_meters: bool) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var L := curve.get_baked_length()
	var n := int(L)
	for i in n:
		var t0 := _frame_at(float(i))
		var t1 := _frame_at(float(i + 1))
		var v0 := float(i)
		var v1 := float(i + 1)
		var quad := [t0.origin + t0.basis.x * a + Vector3.UP * ya, t0.origin + t0.basis.x * b + Vector3.UP * yb,
			t1.origin + t1.basis.x * b + Vector3.UP * yb, t1.origin + t1.basis.x * a + Vector3.UP * ya]
		var uvs := [Vector2(0, v0), Vector2(1, v0), Vector2(1, v1), Vector2(0, v1)]
		for k in [0, 2, 1, 0, 3, 2]:
			st.set_normal(Vector3.UP)
			st.set_uv(uvs[k])
			st.add_vertex(quad[k])
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = mat
	add_child(mi)


func _wall(x: float, y0: float, y1: float, mat: Material) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := int(curve.get_baked_length())
	for i in n:
		var t0 := _frame_at(float(i))
		var t1 := _frame_at(float(i + 1))
		var a0 := t0.origin + t0.basis.x * x
		var a1 := t1.origin + t1.basis.x * x
		var q := [a0 + Vector3.UP * y0, a1 + Vector3.UP * y0, a1 + Vector3.UP * y1, a0 + Vector3.UP * y1]
		var nrm := -t0.basis.x * signf(x)
		for k in [0, 1, 2, 0, 2, 3]:
			st.set_normal(nrm)
			st.add_vertex(q[k])
		for k in [0, 2, 1, 0, 3, 2]:
			st.set_normal(-nrm)
			st.add_vertex(q[k])
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = mat
	add_child(mi)


func _posts(x: float, mat: Material) -> void:
	var L := curve.get_baked_length()
	var d := 0.0
	var box := BoxMesh.new()
	box.size = Vector3(0.12, 0.95, 0.12)
	while d < L:
		var t := _frame_at(d)
		var mi := MeshInstance3D.new()
		mi.mesh = box
		mi.material_override = mat
		mi.position = t.origin + t.basis.x * x + Vector3.UP * 0.47
		add_child(mi)
		d += 4.0


# ---------------------------------------------------------------- cenário
func _build_scenery() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	# mesas (planaltos) ao longe, em camadas
	var mesa_spots := [Vector3(-40, 0, -260), Vector3(70, 0, -320), Vector3(-200, 0, -300), Vector3(180, 0, -200),
		Vector3(-300, 0, -120), Vector3(260, 0, -380), Vector3(10, 0, -480), Vector3(-120, 0, -420)]
	for p in mesa_spots:
		_mesa(p, rng.randf_range(28, 60), rng.randf_range(35, 80), rng)
	# rochas e catos ao lado da estrada
	for i in 90:
		var d := rng.randf_range(0, curve.get_baked_length())
		var t := _frame_at(d)
		var side := -1.0 if rng.randf() < 0.5 else 1.0
		var off := side * rng.randf_range(ROAD_W * 0.5 + 5.0, 45.0)
		var pos := t.origin + t.basis.x * off
		if rng.randf() < 0.45:
			_cactus(pos, rng.randf_range(2.0, 4.5), rng)
		else:
			_rock(pos, rng.randf_range(0.8, 3.5), rng)
	# candeeiros e bandeiras na reta de partida
	var d2 := 0.0
	while d2 < 120.0:
		var t := _frame_at(d2)
		_lamp(t.origin + t.basis.x * (ROAD_W * 0.5 + 2.6), t.basis.x)
		if int(d2) % 24 == 12:
			_banner(t.origin - t.basis.x * (ROAD_W * 0.5 + 3.0), Color("ff7a1a") if int(d2) % 48 == 12 else Color("2f6fe0"))
		d2 += 16.0
	_arch(_frame_at(118.0))
	# moedas e caixas de item na estrada à frente do kart
	var coin_mat := StandardMaterial3D.new()
	coin_mat.albedo_color = Color("ffcc2e")
	coin_mat.metallic = 1.0 if S.material == "pbr" else 0.3
	coin_mat.roughness = 0.25
	coin_mat.emission_enabled = true
	coin_mat.emission = Color("ffb000")
	coin_mat.emission_energy_multiplier = 0.25
	var coin_m: Material = coin_mat if S.material != "toon" else _env_mat(Color("ffd23f"), 0.3, 0.04)
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.55
	cyl.bottom_radius = 0.55
	cyl.height = 0.14
	for i in 6:
		var t := _frame_at(28.0 + i * 5.0)
		var c := MeshInstance3D.new()
		c.mesh = cyl
		c.material_override = coin_m
		var holder := Node3D.new()
		holder.position = t.origin + t.basis.x * 3.6 + Vector3.UP * 1.1
		holder.rotation.y = i * 0.5
		c.rotation_degrees.x = 90
		holder.add_child(c)
		add_child(holder)
		_spin.append(holder)
	var box_mat := ShaderMaterial.new()
	box_mat.shader = load("res://shaders/item_box.gdshader")
	var bm := BoxMesh.new()
	bm.size = Vector3(1.4, 1.4, 1.4)
	var tb := _frame_at(70.0)
	for i in 5:
		var holder := Node3D.new()
		holder.position = tb.origin + tb.basis.x * (-5.2 + i * 2.6) + Vector3.UP * 1.3
		var b := MeshInstance3D.new()
		b.mesh = bm
		b.material_override = box_mat
		b.rotation_degrees = Vector3(25, 0, 20)
		holder.add_child(b)
		add_child(holder)
		_spin.append(holder)


func _mesa(p: Vector3, radius: float, height: float, rng: RandomNumberGenerator) -> void:
	# talude largo em baixo, paredes quase verticais por cima, topo plano
	var segs := 7 if S.material == "toon" else 11
	var layers := 5
	var y := 0.0
	var r := radius * 1.45
	for i in layers:
		var h := height / layers * rng.randf_range(0.75, 1.25)
		var cm := CylinderMesh.new()
		var r_top := r * (0.78 if i == 0 else rng.randf_range(0.9, 0.99))
		cm.bottom_radius = r
		cm.top_radius = r_top
		cm.height = h
		cm.radial_segments = segs
		cm.rings = 1
		var mi := MeshInstance3D.new()
		mi.mesh = cm
		mi.position = p + Vector3(0, y + h * 0.5, 0)
		mi.rotation.y = rng.randf() * TAU
		mi.scale = Vector3(1.0, 1.0, rng.randf_range(0.55, 0.8))
		mi.material_override = _env_mat(S.mesa_a if i % 2 == 0 else S.mesa_b, 0.95, 0.5)
		add_child(mi)
		y += h
		r = r_top


func _cactus(p: Vector3, h: float, rng: RandomNumberGenerator) -> void:
	var green := Color("4f9a4a") if S.material != "clay" else Color("7fa36b")
	if S.material == "toon":
		green = Color("41c45a")
	var m := _env_mat(green, 0.7, 0.05)
	var cap := CapsuleMesh.new()
	cap.radius = h * 0.11
	cap.height = h
	var trunk := MeshInstance3D.new()
	trunk.mesh = cap
	trunk.material_override = m
	trunk.position = p + Vector3.UP * h * 0.5
	add_child(trunk)
	for s in [-1.0, 1.0]:
		if rng.randf() < 0.75:
			var arm := CapsuleMesh.new()
			arm.radius = h * 0.08
			arm.height = h * 0.42
			var a := MeshInstance3D.new()
			a.mesh = arm
			a.material_override = m
			a.position = p + Vector3(s * h * 0.2, h * rng.randf_range(0.45, 0.65), 0)
			add_child(a)
			var con := CapsuleMesh.new()
			con.radius = h * 0.075
			con.height = h * 0.3
			var c := MeshInstance3D.new()
			c.mesh = con
			c.material_override = m
			c.rotation_degrees.z = 90
			c.position = p + Vector3(s * h * 0.1, h * 0.42, 0)
			add_child(c)


func _rock(p: Vector3, s: float, rng: RandomNumberGenerator) -> void:
	var sm := SphereMesh.new()
	sm.radius = s
	sm.height = s * 1.3
	sm.radial_segments = 7 if S.material == "toon" else 16
	sm.rings = 4 if S.material == "toon" else 8
	var mi := MeshInstance3D.new()
	mi.mesh = sm
	mi.position = p + Vector3.UP * s * 0.2
	mi.rotation = Vector3(rng.randf(), rng.randf() * TAU, rng.randf() * 0.4)
	mi.scale = Vector3(1.0, rng.randf_range(0.5, 0.8), rng.randf_range(0.7, 1.1))
	mi.material_override = _env_mat(S.mesa_a.darkened(0.15), 0.95, 0.06)
	add_child(mi)


func _lamp(p: Vector3, out: Vector3) -> void:
	var m := _env_mat(Color("3d3f46") if S.material != "clay" else Color("5b5560"), 0.4, 0.04)
	var pole := CylinderMesh.new()
	pole.top_radius = 0.1
	pole.bottom_radius = 0.14
	pole.height = 8.0
	var mi := MeshInstance3D.new()
	mi.mesh = pole
	mi.material_override = m
	mi.position = p + Vector3.UP * 4.0
	add_child(mi)
	var arm := BoxMesh.new()
	arm.size = Vector3(2.4, 0.14, 0.14)
	var a := MeshInstance3D.new()
	a.mesh = arm
	a.material_override = m
	a.position = p + Vector3.UP * 7.9 - out * 1.1
	a.look_at_from_position(a.position, a.position + out.cross(Vector3.UP), Vector3.UP)
	add_child(a)
	var head := MeshInstance3D.new()
	var hm := SphereMesh.new()
	hm.radius = 0.32
	hm.height = 0.3
	head.mesh = hm
	head.material_override = m
	head.position = p + Vector3.UP * 7.8 - out * 2.2
	add_child(head)


func _banner(p: Vector3, col: Color) -> void:
	var pole := CylinderMesh.new()
	pole.top_radius = 0.07
	pole.bottom_radius = 0.07
	pole.height = 6.0
	var mi := MeshInstance3D.new()
	mi.mesh = pole
	mi.material_override = _env_mat(Color("dddddd"), 0.4, 0.03)
	mi.position = p + Vector3.UP * 3.0
	add_child(mi)
	var flag := BoxMesh.new()
	flag.size = Vector3(0.06, 3.2, 1.2)
	var f := MeshInstance3D.new()
	f.mesh = flag
	f.material_override = _env_mat(col, 0.6, 0.03)
	f.position = p + Vector3(0, 4.2, 0.65)
	add_child(f)


func _arch(t: Transform3D) -> void:
	var m := _env_mat(Color("2a2d36") if S.material != "clay" else Color("6b5a66"), 0.5, 0.08)
	for s in [-1.0, 1.0]:
		var pb := BoxMesh.new()
		pb.size = Vector3(1.2, 9.0, 1.2)
		var p := MeshInstance3D.new()
		p.mesh = pb
		p.material_override = m
		p.position = t.origin + t.basis.x * s * (ROAD_W * 0.5 + 2.0) + Vector3.UP * 4.5
		add_child(p)
	var beam := BoxMesh.new()
	beam.size = Vector3(ROAD_W + 5.2, 2.0, 0.8)
	var b := MeshInstance3D.new()
	b.mesh = beam
	var chk := StandardMaterial3D.new()
	var img := Image.create(16, 2, false, Image.FORMAT_RGB8)
	for x in 16:
		for y in 2:
			img.set_pixel(x, y, Color.WHITE if (x + y) % 2 == 0 else Color("1a1a1a"))
	chk.albedo_texture = ImageTexture.create_from_image(img)
	chk.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	chk.roughness = 0.6
	b.material_override = chk
	b.transform = Transform3D(t.basis, t.origin + Vector3.UP * 9.0)
	add_child(b)


# ---------------------------------------------------------------- kart
func _build_kart() -> void:
	var scene: PackedScene = load(S.model)
	var kart := scene.instantiate() as Node3D
	add_child(kart)
	_apply_style(kart)
	var t := _frame_at(10.0)
	kart.global_transform = Transform3D(t.basis, t.origin - t.basis.x * 2.2)
	kart.rotate_y(deg_to_rad(9.0))
	kart.rotate_object_local(Vector3.FORWARD, deg_to_rad(-3.0))
	# turbo e faíscas de drift
	for s in [-1.0, 1.0]:
		var fl := _flames()
		fl.position = Vector3(s * 0.26, 0.62, 1.15)
		kart.add_child(fl)
		var sp := _sparks(Color(0.5, 0.4, 2.0) if style_id != "c" else Color(2.0, 1.1, 0.4))
		sp.position = Vector3(s * 0.7, 0.1, 0.75)
		kart.add_child(sp)
	var dust := _dust()
	dust.position = Vector3(0, 0.15, 1.0)
	kart.add_child(dust)
	# câmara de perseguição
	var cam := Camera3D.new()
	cam.fov = 70.0
	cam.far = 1500.0
	add_child(cam)
	var kp := kart.global_position
	if shot == "heroi":
		cam.fov = 42.0
		var cpos := kp - t.basis.z * 3.6 - t.basis.x * 2.4 + Vector3.UP * 1.25
		cam.look_at_from_position(cpos, kp + Vector3.UP * 0.75 + t.basis.z * 0.2, Vector3.UP)
	else:
		var cpos := kp + t.basis.z * 4.3 + Vector3.UP * 1.95 + t.basis.x * 0.3
		cam.look_at_from_position(cpos, kp - t.basis.z * 8.0 + Vector3.UP * 0.9, Vector3.UP)
	cam.current = true
	if S.dof:
		var ca := CameraAttributesPractical.new()
		ca.dof_blur_far_enabled = true
		ca.dof_blur_far_distance = 12.0 if shot == "heroi" else 45.0
		ca.dof_blur_far_transition = 60.0
		ca.dof_blur_near_enabled = true
		ca.dof_blur_near_distance = 1.2
		ca.dof_blur_near_transition = 1.5
		ca.dof_blur_amount = 0.12
		cam.attributes = ca


func _apply_style(n: Node) -> void:
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var sm := mi.mesh.surface_get_material(i)
			var key := sm.resource_name if sm else "paint"
			mi.set_surface_override_material(i, _style_mat(key))
	for c in n.get_children():
		_apply_style(c)


func _particle_quad(size: float, additive: bool) -> QuadMesh:
	var q := QuadMesh.new()
	q.size = Vector2(size, size)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if additive:
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(0.5, 0.0)
	m.albedo_texture = gt
	q.material = m
	return q


func _flames() -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = 36
	p.lifetime = 0.22
	p.preprocess = 1.0
	p.local_coords = true
	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3(0, 0.35, 1)
	pm.spread = 14.0
	pm.initial_velocity_min = 3.0
	pm.initial_velocity_max = 5.5
	pm.gravity = Vector3(0, 2.5, 0)
	pm.scale_min = 0.7
	pm.scale_max = 1.3
	var sc := Curve.new()
	sc.add_point(Vector2(0, 0.6))
	sc.add_point(Vector2(0.3, 1.0))
	sc.add_point(Vector2(1, 0.1))
	var sct := CurveTexture.new()
	sct.curve = sc
	pm.scale_curve = sct
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.25, 0.6, 1.0])
	if style_id == "c":
		g.colors = PackedColorArray([Color(2.3, 1.3, 0.5, 1), Color(1.9, 0.75, 0.2, 1), Color(1.0, 0.3, 0.1, 0.7), Color(0.3, 0.1, 0.1, 0)])
	else:
		g.colors = PackedColorArray([Color(2.4, 1.3, 0.45, 1), Color(2.0, 0.6, 0.15, 1), Color(1.2, 0.2, 1.1, 0.7), Color(0.3, 0.05, 0.6, 0)])
	var gt := GradientTexture1D.new()
	gt.gradient = g
	pm.color_ramp = gt
	p.process_material = pm
	p.draw_pass_1 = _particle_quad(0.24, true)
	return p


func _sparks(col: Color) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = 24
	p.lifetime = 0.3
	p.preprocess = 1.0
	p.local_coords = true
	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3(0, 0.8, 1)
	pm.spread = 35.0
	pm.initial_velocity_min = 2.5
	pm.initial_velocity_max = 5.0
	pm.gravity = Vector3(0, -9, 0)
	pm.scale_min = 0.3
	pm.scale_max = 0.6
	pm.color = col
	p.process_material = pm
	p.draw_pass_1 = _particle_quad(0.09, true)
	return p


func _dust() -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = 40
	p.lifetime = 1.2
	p.preprocess = 2.0
	p.local_coords = false
	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3(0, 0.5, 1)
	pm.spread = 40.0
	pm.initial_velocity_min = 1.0
	pm.initial_velocity_max = 2.5
	pm.gravity = Vector3(0, 0.4, 0)
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(0.8, 0.05, 0.2)
	var g := Gradient.new()
	g.set_color(0, Color(S.sand_b.r, S.sand_b.g, S.sand_b.b, 0.22))
	g.set_color(1, Color(S.sand_b.r, S.sand_b.g, S.sand_b.b, 0.0))
	var gt := GradientTexture1D.new()
	gt.gradient = g
	pm.color_ramp = gt
	var sc := Curve.new()
	sc.add_point(Vector2(0, 0.4))
	sc.add_point(Vector2(1, 1.6))
	var sct := CurveTexture.new()
	sct.curve = sc
	pm.scale_curve = sct
	p.process_material = pm
	p.draw_pass_1 = _particle_quad(0.8, false)
	return p


# ---------------------------------------------------------------- HUD
func _build_hud() -> void:
	var ui := CanvasLayer.new()
	add_child(ui)
	var font: Font = load(S.font)
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	ui.add_child(root)
	if style_id == "c":
		var vig := ColorRect.new()
		vig.set_anchors_preset(Control.PRESET_FULL_RECT)
		var vm := ShaderMaterial.new()
		vm.shader = load("res://shaders/vignette.gdshader")
		vig.material = vm
		vig.mouse_filter = Control.MOUSE_FILTER_IGNORE
		root.add_child(vig)

	var pos := Label.new()
	pos.text = "1.º"
	var pos_font: Font = font
	if style_id == "b":
		pos_font = load("res://assets/fonts/LilitaOne-Regular.ttf")
	elif style_id == "c":
		var fv := FontVariation.new()
		fv.base_font = font
		fv.variation_opentype = {"wght": 650}
		pos_font = fv
		font = fv
	pos.add_theme_font_override("font", pos_font)
	pos.add_theme_font_size_override("font_size", 190 if style_id != "c" else 150)
	match style_id:
		"a":
			pos.add_theme_color_override("font_color", Color("ffb21e"))
			pos.add_theme_color_override("font_outline_color", Color("5a2306"))
			pos.add_theme_constant_override("outline_size", 26)
			pos.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.35))
			pos.add_theme_constant_override("shadow_offset_x", 6)
			pos.add_theme_constant_override("shadow_offset_y", 8)
		"b":
			pos.add_theme_color_override("font_color", Color("ffe14a"))
			pos.add_theme_color_override("font_outline_color", Color("120a1e"))
			pos.add_theme_constant_override("outline_size", 34)
			pos.add_theme_color_override("font_shadow_color", Color("ff3b30"))
			pos.add_theme_constant_override("shadow_offset_x", 10)
			pos.add_theme_constant_override("shadow_offset_y", 10)
			pos.rotation_degrees = -8
		"c":
			pos.add_theme_color_override("font_color", Color("fff4e0"))
			pos.add_theme_color_override("font_outline_color", Color("8a4a3a"))
			pos.add_theme_constant_override("outline_size", 14)
	pos.position = Vector2(1530, 790) if style_id != "c" else Vector2(1580, 830)
	root.add_child(pos)

	var pills := HBoxContainer.new()
	pills.position = Vector2(60, 950)
	pills.add_theme_constant_override("separation", 14)
	root.add_child(pills)
	pills.add_child(_pill("● 03", font))
	pills.add_child(_pill("VOLTA 1/3", font))

	var item := Panel.new()
	item.position = Vector2(60, 50)
	item.size = Vector2(150, 150)
	item.add_theme_stylebox_override("panel", _box_style(true))
	root.add_child(item)
	var q := Label.new()
	q.text = "?"
	q.add_theme_font_override("font", font)
	q.add_theme_font_size_override("font_size", 96)
	q.add_theme_color_override("font_color", Color("ffd23f") if style_id != "c" else Color("8a4a3a"))
	q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	q.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	q.set_anchors_preset(Control.PRESET_FULL_RECT)
	item.add_child(q)

	# minimapa
	var mm := Node2D.new()
	mm.position = Vector2(1700, 160)
	root.add_child(mm)
	var pts := PackedVector2Array()
	var L := curve.get_baked_length()
	var d := 0.0
	while d <= L:
		var p := curve.sample_baked(d)
		pts.append(Vector2(p.x, p.z) * 1.05)
		d += 4.0
	pts.append(pts[0])
	var outline := Line2D.new()
	outline.points = pts
	outline.width = 18
	outline.default_color = Color(0, 0, 0, 0.35) if style_id != "b" else Color("120a1e")
	outline.joint_mode = Line2D.LINE_JOINT_ROUND
	mm.add_child(outline)
	var line := Line2D.new()
	line.points = pts
	line.width = 10
	line.default_color = Color(1, 1, 1, 0.9) if style_id != "c" else Color("fff4e0")
	line.joint_mode = Line2D.LINE_JOINT_ROUND
	mm.add_child(line)
	var dot := Polygon2D.new()
	var circ := PackedVector2Array()
	for i in 20:
		circ.append(Vector2.from_angle(i * TAU / 20) * 13)
	dot.polygon = circ
	dot.color = Color("ff7a1a")
	var kp := curve.sample_baked(10.0)
	dot.position = Vector2(kp.x, kp.z) * 1.05
	mm.add_child(dot)


func _box_style(big: bool) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	match style_id:
		"a":
			sb.bg_color = Color(0.08, 0.09, 0.13, 0.62)
			sb.border_color = Color(1, 1, 1, 0.25)
			sb.set_border_width_all(3)
			sb.set_corner_radius_all(26 if big else 22)
		"b":
			sb.bg_color = Color("2d7dff")
			sb.border_color = Color("120a1e")
			sb.set_border_width_all(7)
			sb.set_corner_radius_all(14)
			sb.shadow_color = Color("120a1e")
			sb.shadow_offset = Vector2(6, 7)
			sb.shadow_size = 1
		"c":
			sb.bg_color = Color("fff4e0e6")
			sb.border_color = Color("e8b688")
			sb.set_border_width_all(4)
			sb.set_corner_radius_all(40)
	sb.content_margin_left = 26
	sb.content_margin_right = 26
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	return sb


func _pill(txt: String, font: Font) -> PanelContainer:
	var pc := PanelContainer.new()
	pc.add_theme_stylebox_override("panel", _box_style(false))
	var l := Label.new()
	l.text = txt
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", 52)
	l.add_theme_color_override("font_color", Color.WHITE if style_id != "c" else Color("6b3a2e"))
	if style_id == "b":
		l.add_theme_color_override("font_outline_color", Color("120a1e"))
		l.add_theme_constant_override("outline_size", 12)
	pc.add_child(l)
	return pc
