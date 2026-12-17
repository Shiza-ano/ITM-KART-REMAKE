extends RefCounted
## Materiais do estilo A aplicados por nome aos modelos importados (.glb).
## Convenções no nome do material: "eye_<hex>" olho com íris; "*_fur" pelo/peluche; "*_fabric" tecido;
## "*_wood" madeira (textura Poly Haven); "*_glow" emissivo; tudo usa a oclusão cozida nas cores dos vértices.

const EYE := preload("res://shaders/eye.gdshader")
const FACE := preload("res://shaders/face.gdshader")
static var faces := {}

## Lê a descrição da cara (<modelo>.face.json) que vem ao lado do .glb.
static func load_faces(glb_path: String) -> void:
	var p := glb_path.replace(".glb", ".face.json")
	if not FileAccess.file_exists(p):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(p))
	if d is Dictionary:
		for k in d:
			faces[k] = d[k]
static var _cache := {}
static var _noise_fine: NoiseTexture2D
static var _noise_fabric: NoiseTexture2D

static func apply(root: Node) -> void:
	if root is MeshInstance3D:
		var mi := root as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			if m == null:
				continue
			var has_vc: bool = (mi.mesh.surface_get_format(i) & Mesh.ARRAY_FORMAT_COLOR) != 0
			mi.set_surface_override_material(i, convert_mat(m, has_vc))
	for c in root.get_children():
		apply(c)

static func _noise(freq: float, strength: float) -> NoiseTexture2D:
	var fn := FastNoiseLite.new()
	fn.noise_type = FastNoiseLite.TYPE_CELLULAR if strength > 8.0 else FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	fn.frequency = freq
	var t := NoiseTexture2D.new()
	t.width = 512
	t.height = 512
	t.seamless = true
	t.as_normal_map = true
	t.bump_strength = strength
	t.noise = fn
	return t

static func convert_mat(src: Material, vc: bool) -> Material:
	var key := "%s|%s" % [src.resource_name, vc]
	if _cache.has(key):
		return _cache[key]
	var n := src.resource_name
	var out: Material
	if n.begins_with("face_") and faces.has(n):
		var fm := ShaderMaterial.new()
		fm.shader = FACE
		var fd: Dictionary = faces[n]
		for k in fd:
			var v = fd[k]
			if v is String:
				fm.set_shader_parameter(k, Color(v))
			elif v is Array and v.size() == 3:
				fm.set_shader_parameter(k, Vector3(v[0], v[1], v[2]))
			elif v is Array and v.size() == 4:
				fm.set_shader_parameter(k, Vector4(v[0], v[1], v[2], v[3]))
			elif v is Array and v.size() == 2:
				fm.set_shader_parameter(k, Vector2(v[0], v[1]))
			elif k in ["eye_style", "mouth_style"]:
				fm.set_shader_parameter(k, int(v))
			else:
				fm.set_shader_parameter(k, float(v))
		if src is StandardMaterial3D:
			fm.set_shader_parameter("roughness", (src as StandardMaterial3D).roughness)
		out = fm
	elif n.begins_with("eye_"):
		var sm := ShaderMaterial.new()
		sm.shader = EYE
		sm.set_shader_parameter("iris_color", Color(n.substr(4, 6)))
		out = sm
	elif src is StandardMaterial3D:
		var m := (src as StandardMaterial3D).duplicate() as StandardMaterial3D
		m.vertex_color_use_as_albedo = vc
		m.rim_enabled = true
		m.rim = 0.18
		m.rim_tint = 0.5
		if vc and not n.ends_with("_wood"):
			m.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
			m.rim = 0.3
		if n == "vidro":
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.albedo_color.a = 0.28
			m.roughness = 0.02
			m.metallic_specular = 0.9
			m.vertex_color_use_as_albedo = false
		if n.ends_with("_fur"):
			if _noise_fine == null: _noise_fine = _noise(0.06, 10.0)
			m.normal_enabled = true
			m.normal_texture = _noise_fine
			m.normal_scale = 0.6
			m.uv1_triplanar = true
			m.uv1_scale = Vector3(14, 14, 14)
			m.rim = 0.45
			m.rim_tint = 0.2
		elif n.ends_with("_fabric"):
			if _noise_fabric == null: _noise_fabric = _noise(0.25, 3.0)
			m.normal_enabled = true
			m.normal_texture = _noise_fabric
			m.normal_scale = 0.35
			m.uv1_triplanar = true
			m.uv1_scale = Vector3(10, 10, 10)
		elif n.ends_with("_wood") or n.ends_with("_rust") or n.ends_with("_leather"):
			var tex := {"_wood": "wood_planks", "_rust": "rusty_metal_03", "_leather": "leather_white"}
			var base: String = tex[n.substr(n.rfind("_"))]
			var keep := m.albedo_color
			m.albedo_texture = load("res://art/textures/polyhaven/%s_albedo.jpg" % base)
			m.albedo_color = keep.lightened(0.15) if n.ends_with("_leather") else Color.WHITE.lerp(keep, 0.35)
			m.normal_enabled = true
			m.normal_texture = load("res://art/textures/polyhaven/%s_normal.jpg" % base)
			m.roughness_texture = load("res://art/textures/polyhaven/%s_rough.jpg" % base)
			m.uv1_triplanar = true
			m.uv1_scale = Vector3(1.2, 1.2, 1.2)
		out = m
	else:
		out = src
	_cache[key] = out
	return out
