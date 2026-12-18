"""Pinta um .blend em que o Augusto já separou algumas peças à mão.
- As peças dele ficam como estão e recebem a cor pelo nome (focinho, nariz, olho...).
- O objeto maior (o que ainda não foi separado) é dividido por zonas de cor com o paint_zonas.py.
Uso: python3 tools/hy3d/pintar_blend.py <nome> <entrada.blend> <saída.blend>"""
import os
import subprocess
import sys

import bpy  # noqa (antes do bmesh)
import bmesh
import bpy
from mathutils import Vector

name, src, dst = sys.argv[1:4]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
tmp = "/tmp/pintar_" + name
os.makedirs(tmp, exist_ok=True)

# cor por nome de peça feita à mão (o que contém a palavra-chave)
CORES_MAO = {
    "kuma": [("focinho", "focinho", "#f0dccd"), ("nariz", "nariz", "#1e1a34"), ("olho", "olho", "#1e1a34"),
             ("sobrancelha", "sobrancelha", "#1e1a34"), ("orelha", "orelha_dentro", "#8a3a1b"),
             ("faixa", "faixa", "#1e1a34"), ("kimono", "kimono", "#e6e2ee"), ("calca", "calcas", "#e6e2ee")],
}


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]


def mat(nm, hexc):
    m = bpy.data.materials.get(nm) or bpy.data.materials.new(nm)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(hexc)
    b.inputs["Roughness"].default_value = 0.6
    m.diffuse_color = lin(hexc)
    return m


bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
main = max(meshes, key=lambda o: len(o.data.polygons))
small = [o for o in meshes if o is not main]
print("PRINCIPAL", main.name, len(main.data.polygons), "faces; peças à mão:", [o.name for o in small])

# 1) o resto vai para o paint_zonas (separa por zonas de cor) através de um .glb temporário
bpy.ops.object.select_all(action="DESELECT")
main.select_set(True)
bpy.context.view_layer.objects.active = main
bpy.ops.export_scene.gltf(filepath=f"{tmp}/resto.glb", export_format="GLB", use_selection=True)
r = subprocess.run([sys.executable, f"{ROOT}/tools/hy3d/paint_zonas.py", name, f"{tmp}/resto.glb",
                    f"{ROOT}/build/hy3d/ficha.png", f"{ROOT}/build/hy3d/caixas.json", f"{tmp}/resto_z.glb"],
                   capture_output=True, text=True, cwd=ROOT)
print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("PECA", "ZONAS", "PINTADO"))))
if r.returncode != 0:
    print(r.stdout[-2000:], r.stderr[-2000:])
    sys.exit(1)

# 2) trocar o objeto grande pelas peças por zona
bpy.data.objects.remove(main)
with bpy.data.libraries.load(f"{tmp}/resto_z.blend") as (src_data, dst_data):
    dst_data.objects = [n for n in src_data.objects]
col = bpy.context.scene.collection
new = []
for o in dst_data.objects:
    if o is not None and o.type == "MESH":
        col.objects.link(o)
        new.append(o)

# 3) peças à mão: cor pelo nome
regras = CORES_MAO.get(name, [])
for o in small:
    low = o.name.lower()
    hit = next(((nm, hx) for (key, nm, hx) in regras if key in low), None)
    if hit is None:   # sem nome conhecido: a peça mais pequena dentro da cara costuma ser um olho
        hit = ("olho", "#1e1a34") if len(o.data.polygons) < 200 else ("peca", "#888888")
    nm, hx = hit
    base = nm
    if nm == "olho":
        xs = [(o.matrix_world @ v.co).x for v in o.data.vertices]
        nm = "olho_direito" if sum(xs) / len(xs) > 0 else "olho_esquerdo"
    o.name = o.data.name = nm
    o.data.materials.clear()
    o.data.materials.append(mat(f"{name}_{base}", hx))

# 4) Kuma: a zona escura divide-se em sobrancelhas (na cabeça) e faixa (no corpo);
#    o interior das orelhas sai do pelo (faces da orelha viradas para a frente)
if name == "kuma":
    for o in list(new):
        if o.name.startswith("faixa_olhos"):
            bm = bmesh.new()
            bm.from_mesh(o.data)
            head = [f for f in bm.faces if f.calc_center_median().z > 0.3]
            bmesh.ops.delete(bm, geom=head, context="FACES")
            bm.to_mesh(o.data)
            bm.free()
            o.name = o.data.name = "faixa"
            o2 = o.copy()
            o2.data = o.data.copy()
            col.objects.link(o2)
    # (a cópia é feita a partir do original antes do corte, por isso refaz-se a partir do resto_z)
    with bpy.data.libraries.load(f"{tmp}/resto_z.blend") as (s2, d2):
        d2.objects = [n for n in s2.objects if n.startswith("faixa_olhos")]
    for o in d2.objects:
        col.objects.link(o)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        body = [f for f in bm.faces if f.calc_center_median().z <= 0.3]
        bmesh.ops.delete(bm, geom=body, context="FACES")
        bm.to_mesh(o.data)
        bm.free()
        o.name = o.data.name = "sobrancelhas"
    for o in [o for o in col.objects if o.name.startswith("faixa.")]:
        bpy.data.objects.remove(o)
    pelo = next(o for o in col.objects if o.name.startswith("pelo"))
    bm = bmesh.new()
    bm.from_mesh(pelo.data)
    ear = [f for f in bm.faces if f.calc_center_median().z > 0.75 and abs(f.calc_center_median().x) > 0.4
           and f.normal.y < -0.45]
    if ear:
        r_ = bmesh.ops.split(bm, geom=ear)
        bm.to_mesh(pelo.data)
        bm.free()
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = pelo
        pelo.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="DESELECT")
        bpy.ops.object.mode_set(mode="OBJECT")
        bm = bmesh.new()
        bm.from_mesh(pelo.data)
        for f in bm.faces:
            c = f.calc_center_median()
            f.select = c.z > 0.75 and abs(c.x) > 0.4 and f.normal.y < -0.45
        bm.to_mesh(pelo.data)
        bm.free()
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.separate(type="SELECTED")
        bpy.ops.object.mode_set(mode="OBJECT")
        orel = [o for o in bpy.context.selected_objects if o is not pelo][0]
        orel.name = orel.data.name = "orelhas_dentro"
        orel.data.materials.clear()
        orel.data.materials.append(mat("kuma_orelha_dentro", "#8a3a1b"))
    for o in col.objects:
        if o.name.startswith("sobrancelhas"):
            o.data.materials.clear()
            o.data.materials.append(mat("kuma_sobrancelhas", "#1e1a34"))
for o in col.objects:
    if o.type == "MESH":
        for m in o.data.materials:
            b = m.node_tree.nodes.get("Principled BSDF") if m and m.use_nodes else None
            if b:
                m.diffuse_color = b.inputs["Base Color"].default_value
        print("PECA_FINAL", o.name, len(o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(dst))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=os.path.abspath(dst).replace(".blend", ".glb"), export_format="GLB",
                          use_selection=True)
print("FEITO", dst)
