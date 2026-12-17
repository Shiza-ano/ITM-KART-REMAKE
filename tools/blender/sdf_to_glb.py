"""Converte a malha esculpida (npz + json) num .glb pronto para o Godot.
Uso: python3 tools/blender/sdf_to_glb.py <entrada.npz> <spec.json> <saida.glb>

Passos: um objeto por peça, um material por etiqueta, suavizar (tira os degraus do marching cubes),
reduzir polígonos, normais suaves, oclusão de ambiente cozida nas cores dos vértices (sombra nas dobras,
nas axilas, à volta dos olhos) e olhos como esferas separadas com material próprio."""
import json
import math
import sys

import bpy
import numpy as np
from mathutils import Vector

src, spec_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
spec = json.load(open(spec_path))
data = np.load(src)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

MATS = {}


def hex_rgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def material(name):
    if name in MATS:
        return MATS[name]
    d = spec["materials"].get(name, {"color": "#ff00ff"})
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*hex_rgb(d["color"]), 1.0)
    b.inputs["Roughness"].default_value = d.get("rough", 0.5)
    b.inputs["Metallic"].default_value = d.get("metal", 0.0)
    if d.get("coat", 0) > 0:
        b.inputs["Coat Weight"].default_value = d["coat"]
        b.inputs["Coat Roughness"].default_value = 0.1
    if d.get("emit", 0) > 0:
        b.inputs["Emission Color"].default_value = (*hex_rgb(d["color"]), 1.0)
        b.inputs["Emission Strength"].default_value = d["emit"]
    MATS[name] = m
    return m


objs = sorted({k.split("__")[0] for k in data.files})
made = []
for name in objs:
    v, f, l, mats = (data[f"{name}__{s}"] for s in "vflm")
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f.tolist())
    me.update()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    for m in mats:
        ob.data.materials.append(material(str(m)))
    # etiqueta da face = etiqueta mais comum dos 3 vértices
    fl = l[f]
    lab = np.where(fl[:, 1] == fl[:, 2], fl[:, 1], fl[:, 0])
    me.polygons.foreach_set("material_index", lab.astype(np.int32))
    made.append(ob)

ospec = spec.get("objects", {})
for ob in made:
    o = ospec.get(ob.name, {})
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    # suavizar sem encolher (corrective smooth) e reduzir
    cs = ob.modifiers.new("cs", "CORRECTIVE_SMOOTH")
    cs.iterations = o.get("smooth", 6)
    cs.smooth_type = "LENGTH_WEIGHTED"
    cs.use_only_smooth = True
    bpy.ops.object.modifier_apply(modifier="cs")
    tris = len(ob.data.polygons)
    target = o.get("tris", spec.get("tris", 90000))
    if tris > target:
        dm = ob.modifiers.new("dec", "DECIMATE")
        dm.ratio = target / tris
        dm.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier="dec")
    for p in ob.data.polygons:
        p.use_smooth = True
    ang = o.get("sharp", None)
    if ang:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
    ob.select_set(False)

# olhos e outras esferas separadas
for e in spec.get("spheres", []):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=e["r"], location=e["c"], segments=48, ring_count=24)
    ob = bpy.context.object
    ob.name = e["name"]
    d = Vector(e.get("dir", (0, 1, 0))).normalized()
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("Z", "Y")
    if "scale" in e:
        ob.scale = e["scale"]
    ob.data.materials.append(material(e["mat"]))
    for p in ob.data.polygons:
        p.use_smooth = True
    made.append(ob)

# oclusão de ambiente nas cores dos vértices (Cycles, CPU)
if spec.get("ao", True):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = spec.get("ao_samples", 24)
    scene.world = bpy.data.worlds.new("w")
    scene.world.light_settings.distance = spec.get("ao_dist", 0.12)
    for ob in made:
        if ob.name.startswith("eye") or ob.name in spec.get("no_ao", []):
            continue
        attr = ob.data.color_attributes.new("ao", "FLOAT_COLOR", "POINT")
        ob.data.color_attributes.active_color = attr
        for o2 in made:
            o2.select_set(False)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
        n = len(attr.data)
        c = np.zeros(n * 4, np.float32)
        attr.data.foreach_get("color", c)
        c = c.reshape(-1, 4)
        lo = spec.get("ao_floor", 0.45)
        c[:, :3] = lo + (1.0 - lo) * c[:, :3] ** 0.8
        if spec.get("paint"):
            co = np.zeros(len(ob.data.vertices) * 3, np.float32)
            ob.data.vertices.foreach_get("co", co)
            z = co.reshape(-1, 3)[:, 2]
            g = np.clip((z - z.min()) / max(z.max() - z.min(), 1e-4), 0, 1)
            c[:, :3] *= (0.8 + 0.2 * g)[:, None]
        c[:, 3] = 1.0
        attr.data.foreach_set("color", c.ravel())
        print("AO", ob.name, n)

for ob in made:
    ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True,
                          export_vertex_color="ACTIVE", export_all_vertex_colors=False)
print("OK", out, sum(len(o.data.polygons) for o in made), "faces")
