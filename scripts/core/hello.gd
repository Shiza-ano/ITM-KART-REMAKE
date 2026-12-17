extends Node3D
## Fase 0: cena 3D mínima que prova que o export para Windows funciona.

var _cube: MeshInstance3D

func _ready() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color("3d8fe0")
	sky_mat.sky_horizon_color = Color("bfe3f7")
	env.sky.sky_material = sky_mat
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -30, 0)
	sun.shadow_enabled = true
	add_child(sun)

	_cube = MeshInstance3D.new()
	_cube.mesh = BoxMesh.new()
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("ff7a1a")
	mat.roughness = 0.35
	_cube.material_override = mat
	add_child(_cube)

	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(20, 20)
	ground.mesh = plane
	ground.position.y = -1.0
	add_child(ground)

	var cam := Camera3D.new()
	cam.position = Vector3(0, 1.5, 4)
	add_child(cam)
	cam.look_at(Vector3.ZERO)
	cam.current = true

	var label := Label.new()
	label.text = "ITM Kart — Remake · Fase 0 (Godot %s)" % Engine.get_version_info().string
	label.add_theme_font_size_override("font_size", 40)
	label.position = Vector2(40, 30)
	var ui := CanvasLayer.new()
	ui.add_child(label)
	add_child(ui)
	print("[ITM] hello pronto, renderer=", RenderingServer.get_current_rendering_method())

func _process(delta: float) -> void:
	_cube.rotate_y(delta * 1.2)
	_cube.rotate_x(delta * 0.5)
