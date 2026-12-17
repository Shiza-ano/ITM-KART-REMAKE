"""Constrói um piloto v4, exporta art/chars/<nome>.glb (com esqueleto) e faz a comparação com a ficha.
Uso: python3 tools/toy/ficha_build.py <nome> [--sem-render]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy
import toy as T
import ficha as F
from mathutils import Vector

COLS = {"kuma": 254, "dino": 527, "gaviao": 790, "coxinha": 1047, "cria": 1295}
GROUND = [240, 493, 740, 990]          # linha do chão de cada fila na ficha (píxeis)
VIEWS = [("frente", (0, 1)), ("lado", (1, 0)), ("costas", (0, -1)), ("tres_quartos", (-0.6, 0.8))]
PX = 222.0                              # píxeis por metro na ficha

name = sys.argv[1]
T.reset()
bones = F.BUILDERS[name]()
out = os.path.abspath(f"art/chars/{name}.glb")
T.export(out, bones=bones)
if "--sem-render" in sys.argv:
    sys.exit(0)

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 24
sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = 300, 250
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w2")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.55, 0.85, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
sc.world = w
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = 300 / PX
key = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN"))
key.data.energy = 3.2
key.data.angle = math.radians(25)
sc.collection.objects.link(key)
rim = bpy.data.objects.new("rim", bpy.data.lights.new("rim", "SUN"))
rim.data.energy = 2.0
sc.collection.objects.link(rim)
zc = (240 - 125) / PX
for vn, (dx, dy) in VIEWS:
    d = Vector((dx, dy, 0)).normalized()
    cam.location = Vector((0, 0, zc)) + d * 5
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    # luz principal de cima, à frente e à esquerda da câmara; contraluz por trás
    side = d.cross(Vector((0, 0, 1)))
    kd = (d * 1.0 - side * 0.6 + Vector((0, 0, 1.3))).normalized()
    key.rotation_euler = (-kd).to_track_quat("-Z", "Y").to_euler()
    rd = (-d + side * 0.8 + Vector((0, 0, 0.8))).normalized()
    rim.rotation_euler = (-rd).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"/tmp/ficha_{name}_{vn}.png"
    bpy.ops.render.render(write_still=True)

from PIL import Image, ImageDraw
alvo = Image.open("build/ficha/alvo.png").convert("RGB")
cx = COLS[name]
g = Image.new("RGB", (600 * 2, 500 * 4), (30, 90, 220))
for r, (vn, _) in enumerate(VIEWS):
    a = alvo.crop((cx - 150, GROUND[r] - 240, cx + 150, GROUND[r] + 10)).resize((600, 500), Image.LANCZOS)
    g.paste(a, (0, r * 500))
    bg = Image.new("RGB", (600, 500), a.getpixel((8, 8)))
    m = Image.open(f"/tmp/ficha_{name}_{vn}.png").convert("RGBA").resize((600, 500), Image.LANCZOS)
    bg.paste(m, (0, 0), m)
    g.paste(bg, (600, r * 500))
    dr = ImageDraw.Draw(g)
    for x0 in (0, 600):
        dr.line((x0, r * 500 + 480, x0 + 600, r * 500 + 480), fill=(255, 255, 0))
g.save(f"/tmp/cmp_{name}.jpg", quality=85)
print("comparação: /tmp/cmp_" + name + ".jpg")
