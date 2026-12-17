"""Faz a ficha de 4 vistas (frente, 3/4, lado, costas) de um piloto ORIGINAL reconstruído (build/orig/orig_<id>.glb).
Uso: python3 tools/assets/ficha_original.py <id> [<id> ...]   -> build/fichas/raw/<id>_<vista>.png"""
import math
import os
import sys

import bpy
from mathutils import Vector

VIEWS = [("frente", (0, 1)), ("tres_quartos", (0.62, 0.78)), ("lado", (1, 0)), ("costas", (0, -1))]
os.makedirs("build/fichas/raw", exist_ok=True)

for pid in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(f"build/orig/orig_{pid}.glb"))
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    mn, mx = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    ctr = (mn + mx) / 2
    size = mx - mn
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 24
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = 520, 700
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.65, 0.95, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    sc.world = w
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    span = max(size.z * 1.12, max(size.x, size.y) * 1.12 * 700 / 520)
    cam.data.ortho_scale = span
    key = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN"))
    key.data.energy = 3.5
    key.data.angle = math.radians(20)
    sc.collection.objects.link(key)
    rim = bpy.data.objects.new("rim", bpy.data.lights.new("rim", "SUN"))
    rim.data.energy = 2.5
    sc.collection.objects.link(rim)
    for vn, (dx, dy) in VIEWS:
        d = Vector((dx, dy, 0.12)).normalized()
        cam.location = ctr + d * (max(size) * 4 + 2)
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        side = Vector((dx, dy, 0)).normalized().cross(Vector((0, 0, 1)))
        kd = (Vector((dx, dy, 0)) - side * 0.7 + Vector((0, 0, 1.2))).normalized()
        key.rotation_euler = (-kd).to_track_quat("-Z", "Y").to_euler()
        rd = (-Vector((dx, dy, 0)) + side * 0.8 + Vector((0, 0, 0.6))).normalized()
        rim.rotation_euler = (-rd).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.abspath(f"build/fichas/raw/{pid}_{vn}.png")
        bpy.ops.render.render(write_still=True)
    print("FICHA", pid, "ok", tuple(round(v, 2) for v in size))
