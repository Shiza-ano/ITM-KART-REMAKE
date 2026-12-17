"""Renders de 4 vistas de um .glb pintado, ao lado da ficha. Uso: python3 tools/hy3d/preview.py <nome> <glb> <saida.jpg>"""
import json, math, os, sys
import bpy
from mathutils import Vector
name, glb, outp = sys.argv[1:4]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb))
obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
mn, mx = Vector((1e9,) * 3), Vector((-1e9,) * 3)
for o in obs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
ctr = (mn + mx) / 2
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = 32; sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = 420, 520
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.1
sc.world = w
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = (mx.z - mn.z) * 1.1 * 520 / 420 * 420 / 520 * 1.0 + 0.0
cam.data.ortho_scale = max((mx.z - mn.z) * 1.08 * 420 / 520, (mx - mn).length * 0.0) / (420 / 520)
sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 1.2; sc.collection.objects.link(sun)
names = [("frente", (0, -1)), ("tres_quartos", (-0.62, -0.78)), ("lado", (-1, 0)), ("costas", (0, 1))]
for vn, (dx, dy) in names:
    d = Vector((dx, dy, 0.08)).normalized()
    cam.location = ctr + d * 6
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sun.rotation_euler = (-(d + Vector((0.3, 0, 1)))).normalized().to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"/tmp/pv_{name}_{vn}.png"
    bpy.ops.render.render(write_still=True)
from PIL import Image
ref = Image.open("build/hy3d/ficha.png").convert("RGB")
boxes = json.load(open("build/hy3d/caixas.json"))
rows = {"frente": "frente", "tres_quartos": "tres_quartos", "lado": "lado", "costas": "costas"}
g = Image.new("RGB", (420 * 4, 520 * 2), (30, 90, 220))
for i, (vn, _) in enumerate(names):
    x0, y0, x1, y1 = boxes[f"{name}/{rows[vn]}"]
    cx, h = (x0 + x1) / 2, (y1 - y0) * 1.08
    a = ref.crop((int(cx - h * 420 / 520 / 2), int(y1 - h * 0.98), int(cx + h * 420 / 520 / 2), int(y1 + h * 0.02))).resize((420, 520))
    g.paste(a, (i * 420, 0))
    bg = Image.new("RGB", (420, 520), a.getpixel((5, 5)))
    m = Image.open(f"/tmp/pv_{name}_{vn}.png").convert("RGBA")
    bg.paste(m, (0, 0), m)
    g.paste(bg, (i * 420, 520))
g.save(outp, quality=88)
print("PREVIEW", outp)
