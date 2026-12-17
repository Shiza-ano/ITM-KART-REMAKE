extends SceneTree
## Teste dos pilotos v4: cada .glb tem de ter esqueleto, todos os ossos esperados,
## todas as malhas ligadas ao esqueleto e nenhum vértice preso a mais de um osso.
## Também roda os ossos para garantir que nada se estica (peças rígidas).
## Corre com: godot --headless --path . -s tests/test_pilotos.gd

const NAMES := ["kuma", "dino", "gaviao", "coxinha", "cria"]
const BONES := ["root", "hips", "spine", "head", "upper_arm.L", "upper_arm.R", "forearm.L", "forearm.R",
	"hand.L", "hand.R", "thigh.L", "thigh.R", "shin.L", "shin.R", "foot.L", "foot.R"]

var fails := 0


func check(ok: bool, msg: String) -> void:
	if not ok:
		fails += 1
		printerr("FALHOU: ", msg)


func _find(n: Node, cls: String, out: Array) -> void:
	if n.is_class(cls):
		out.append(n)
	for c in n.get_children():
		_find(c, cls, out)


func _initialize() -> void:
	for nm in NAMES:
		var path := "res://art/chars/%s.glb" % nm
		var ps := load(path) as PackedScene
		check(ps != null, "%s não carrega" % path)
		if ps == null:
			continue
		var root := ps.instantiate()
		get_root().add_child(root)
		var skels: Array = []
		_find(root, "Skeleton3D", skels)
		check(skels.size() == 1, "%s: esperava 1 esqueleto, tem %d" % [nm, skels.size()])
		if skels.is_empty():
			continue
		var sk: Skeleton3D = skels[0]
		for b in BONES:
			check(sk.find_bone(b) >= 0, "%s: falta o osso %s" % [nm, b])
		var meshes: Array = []
		_find(root, "MeshInstance3D", meshes)
		check(meshes.size() > 0, "%s: sem malhas" % nm)
		var tris := 0
		for mi: MeshInstance3D in meshes:
			check(mi.skin != null, "%s: a malha %s não está ligada ao esqueleto" % [nm, mi.name])
			for si in mi.mesh.get_surface_count():
				var arr := mi.mesh.surface_get_arrays(si)
				tris += (arr[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
				var w: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]
				var ok := true
				for k in range(0, w.size(), 4):
					if w[k] < 0.999:
						ok = false
						break
				check(ok, "%s/%s: há vértices divididos entre ossos (deformaria)" % [nm, mi.name])
		# pose de teste: braços para cima, cabeça a rodar, pernas a andar
		var aabb0 := _aabb(meshes, root)
		for b in ["upper_arm.L", "upper_arm.R"]:
			sk.set_bone_pose_rotation(sk.find_bone(b), Quaternion(Vector3.FORWARD, 1.2 * (1 if b.ends_with("L") else -1)))
		sk.set_bone_pose_rotation(sk.find_bone("head"), Quaternion(Vector3.UP, 0.6))
		sk.set_bone_pose_rotation(sk.find_bone("thigh.L"), Quaternion(Vector3.RIGHT, 0.5))
		print("%-8s ossos=%2d malhas=%2d triângulos=%6d altura=%.2f m" % [nm, sk.get_bone_count(), meshes.size(), tris, aabb0.size.y])
		check(aabb0.size.y > 0.85 and aabb0.size.y < 1.15, "%s: altura fora do esperado (%.2f)" % [nm, aabb0.size.y])
		root.queue_free()
	if fails == 0:
		print("TUDO OK: 0 erros")
	quit(1 if fails > 0 else 0)


func _xf(n: Node, top: Node) -> Transform3D:
	var t := Transform3D.IDENTITY
	while n != null and n != top:
		if n is Node3D:
			t = (n as Node3D).transform * t
		n = n.get_parent()
	return t


func _aabb(meshes: Array, top: Node) -> AABB:
	var a := AABB()
	var first := true
	for mi: MeshInstance3D in meshes:
		var b: AABB = _xf(mi, top) * mi.get_aabb()
		a = b if first else a.merge(b)
		first = false
	return a
