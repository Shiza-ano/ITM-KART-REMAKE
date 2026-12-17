extends Node3D
## Estúdio para ver modelos: HDRI, sol, chão. Uso:
## godot --path . res://lab/viewer.tscn -- --model=res://art/chars/kuma.glb --view=34|frente|lado|tras|cima [--hdri=nome] [--zoom=1.0]

const MatLib := preload("res://scripts/core/mat_lib.gd")
var model_paths: PackedStringArray = []
var view := "34"
var hdri := "kloofendal_48d_partly_cloudy"
var zoom := 1.0
var spacing := 1.6
var pose := ""

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--model="): model_paths = a.get_slice("=", 1).split(",")
		elif a.begins_with("--view="): view = a.get_slice("=", 1)
		elif a.begins_with("--hdri="): hdri = a.get_slice("=", 1)
		elif a.begins_with("--zoom="): zoom = float(a.get_slice("=", 1))
		elif a.begins_with("--spacing="): spacing = float(a.get_slice("=", 1))
		elif a.begins_with("--pose="): pose = a.get_slice("=", 1)
	var env := Environment.new()
	var sky := Sky.new()
	var pm := PanoramaSkyMaterial.new()
	pm.panorama = load("res://art/hdri/%s_2k.hdr" % hdri)
	sky.sky_material = pm
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("d9d4cc")
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 1.0
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.0
	env.ssao_enabled = true
	env.ssao_radius = 0.6
	env.ssao_intensity = 1.2
	env.ssil_enabled = true
	env.glow_enabled = true
	env.glow_intensity = 0.4
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.12
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, -35, 0)
	sun.light_energy = 1.6
	sun.light_color = Color("fff1de")
	sun.shadow_enabled = true
	sun.light_angular_distance = 1.5
	sun.directional_shadow_max_distance = 30.0
	add_child(sun)
	var rim := DirectionalLight3D.new()
	rim.rotation_degrees = Vector3(-20, 150, 0)
	rim.light_energy = 0.7
	rim.light_color = Color("cfe3ff")
	add_child(rim)
	var floor_mi := MeshInstance3D.new()
	var cyl := CylinderMesh.new()
	cyl.top_radius = 30.0
	cyl.bottom_radius = 30.0
	cyl.height = 0.02
	floor_mi.mesh = cyl
	var fm := StandardMaterial3D.new()
	fm.albedo_color = Color("cfc8bd")
	fm.roughness = 0.9
	floor_mi.material_override = fm
	floor_mi.position.y = -0.01
	add_child(floor_mi)

	var aabb := AABB()
	var first := true
	var x := -(model_paths.size() - 1) * spacing * 0.5
	for p in model_paths:
		MatLib.load_faces(p)
		var scn: PackedScene = load(p)
		var inst := scn.instantiate() as Node3D
		add_child(inst)
		inst.position.x = x
		x += spacing
		MatLib.apply(inst)
		if pose == "teste":
			_test_pose(inst)
		var bb := _aabb(inst, Transform3D.IDENTITY)
		aabb = bb if first else aabb.merge(bb)
		first = false
	var cam := Camera3D.new()
	cam.fov = 30.0
	add_child(cam)
	var c := aabb.get_center()
	var r := aabb.size.length() * 0.5
	var dist := r / sin(deg_to_rad(cam.fov * 0.5)) * 1.05 / zoom
	var dir := Vector3(0.65, 0.22, -0.75)
	match view:
		"frente": dir = Vector3(0, 0.12, -1)
		"lado": dir = Vector3(1, 0.1, 0)
		"esq": dir = Vector3(-1, 0.1, 0)
		"costas": dir = Vector3(0, 0.12, 1)
		"tras": dir = Vector3(-0.5, 0.2, 0.85)
		"cima": dir = Vector3(0.4, 0.9, -0.5)
		"rosto": dir = Vector3(0.35, 0.1, -1); dist *= 0.5; c.y = aabb.position.y + aabb.size.y * 0.78
	cam.look_at_from_position(c + dir.normalized() * dist, c, Vector3.UP)
	cam.current = true
	print("[ITM] viewer ok ", model_paths, " aabb=", aabb)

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
		var b := _aabb(ch, t if n is Node3D else xf)
		if b.size != Vector3.ZERO:
			out = b if not has else out.merge(b)
			has = true
	return out


## Pose de teste do esqueleto: braços no ar, cabeça a rodar, uma perna à frente.
func _test_pose(n: Node) -> void:
	for c in n.find_children("*", "Skeleton3D", true, false):
		var sk := c as Skeleton3D
		var q := func(axis: Vector3, a: float) -> Quaternion: return Quaternion(axis.normalized(), a)
		var set_rot := func(b: String, r: Quaternion) -> void:
			var i := sk.find_bone(b)
			if i >= 0:
				sk.set_bone_pose_rotation(i, sk.get_bone_rest(i).basis.get_rotation_quaternion() * r)
		set_rot.call("upper_arm.L", q.call(Vector3(0, 0, 1), -1.3))
		set_rot.call("upper_arm.R", q.call(Vector3(0, 0, 1), 1.3))
		set_rot.call("forearm.L", q.call(Vector3(1, 0, 0), 0.8))
		set_rot.call("head", q.call(Vector3(0, 1, 0), 0.5))
		set_rot.call("thigh.L", q.call(Vector3(1, 0, 0), -0.6))
		set_rot.call("shin.L", q.call(Vector3(1, 0, 0), 0.6))
		set_rot.call("tail", q.call(Vector3(1, 0, 0), 0.4))
		set_rot.call("wing.R", q.call(Vector3(0, 0, 1), 0.6))
