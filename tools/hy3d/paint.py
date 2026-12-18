"""Pinta um modelo gerado (Hunyuan3D, sem cor) projetando a ficha de personagens nas vistas frente/lado/costas.
Uso: python3 tools/hy3d/paint.py <nome> <modelo.glb> <ficha.png> <caixas.json> <saida.glb>
- Faz UVs, coze posição e normal de cada texel (Cycles), e escolhe a cor de cada texel na vista da ficha
  que melhor o vê (peso = cos^3 do ângulo, com teste de oclusão por z-buffer).
- Dino: acrescenta as placas amarelas do dorso e da cauda. Coxinha: troca a saia de blocos por um guardanapo
  com folhos limpo a toda a volta."""
import json
import math
import os
import sys

import bpy  # noqa (tem de vir antes do bmesh)
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy import ndimage

name, src, ref_path, boxes_path, out = sys.argv[1:6]
TEX = 2048

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(src))
ob = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
if name == "gaviao":                       # este veio virado para +X (bico); a frente dos outros é -Y
    ob.rotation_mode = "XYZ"   # o glTF vem em quaternião: sem isto a rotação era ignorada
    ob.rotation_euler = (0, 0, -math.pi / 2)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in list(bpy.context.scene.objects):
    if o != ob:
        bpy.data.objects.remove(o)
me = ob.data
for p in me.polygons:
    p.use_smooth = True


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]


def plain_mat(nm, hexc, rough=0.55):
    m = bpy.data.materials.new(nm)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = lin(hexc)
    bsdf.inputs["Roughness"].default_value = rough
    return m


def new_obj(nm, bm, mat):
    m2 = bpy.data.meshes.new(nm)
    bm.to_mesh(m2)
    bm.free()
    o = bpy.data.objects.new(nm, m2)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


extras = []
co = np.array([v.co[:] for v in me.vertices])
zmin, zmax = co[:, 2].min(), co[:, 2].max()

# ------------------------------------------------------------------ COXINHA: guardanapo novo
if name == "coxinha":
    z_lo, z_hi = -0.6, -0.2
    bm = bmesh.new()
    bm.from_mesh(me)
    kill = []
    for f in bm.faces:
        c = f.calc_center_median()
        if z_lo < c.z < z_hi and abs(c.x) < 0.62 and not (abs(c.x) > 0.52 and abs(c.y) < 0.24):
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(me)
    bm.free()
    # massa por baixo (fecha o buraco do corpo)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.6 - 0.01, v.co.y * 0.55, v.co.z * 0.3 - 0.36))
    extras.append(new_obj("massa", bm, plain_mat("massa_coxinha", "#e9962c", 0.6)))
    # guardanapo = anel de blocos brancos arredondados, iguais e certinhos a toda a volta (como na ficha)
    wm = plain_mat("guardanapo", "#f3f1f6", 0.65)
    nb = 22
    for i in range(nb):
        a_ = 2 * math.pi * (i + 0.5) / nb
        ca, sa = math.cos(a_), math.sin(a_)
        c = Vector((0.66 * ca - 0.01, 0.6 * sa, -0.39))
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * 0.2, v.co.y * 0.11, v.co.z * 0.36))
        o = new_obj(f"folho{i}", bm, wm)
        bv = o.modifiers.new("b", "BEVEL")
        bv.width = 0.045
        bv.segments = 4
        sd = o.modifiers.new("sd", "SUBSURF")
        sd.levels = 1
        out_dir = Vector((0.66 * ca / 0.66, 0.6 * sa / 0.6, 0)).normalized()
        tang = Vector((0, 0, 1)).cross(out_dir)
        R = Matrix((tang, out_dir, Vector((0, 0, 1)))).transposed() @ Matrix.Rotation(math.radians(-14), 3, "X")
        o.matrix_world = Matrix.Translation(c) @ R.to_4x4()
        extras.append(o)

# ------------------------------------------------------------------ DINO: placas do dorso e da cauda
if name == "dino":
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
    # dorso: raios de trás para a frente no plano x=0, do pescoço até à anca;
    # cauda (vai para trás e para o lado -X): raios de cima, sobre o eixo da cauda medido nas fatias
    path = []
    for z in np.linspace(0.12, -0.3, 22):
        o_ = Vector((0, 3, z))
        hit = bvh.ray_cast(o_, Vector((0, -1, 0)))
        if hit[0] is not None:
            path.append((hit[0], hit[1]))
    for y in np.linspace(0.25, 0.93, 26):
        sl = co[(co[:, 1] >= y - 0.03) & (co[:, 1] < y + 0.03) & (co[:, 2] < -0.3)]
        if len(sl) < 5:
            continue
        xc = float((sl[:, 0].min() + sl[:, 0].max()) / 2)
        hit = bvh.ray_cast(Vector((xc, y, 2)), Vector((0, 0, -1)))
        if hit[0] is not None:
            path.append((hit[0], hit[1]))
    P = [p for p, _ in path]
    L = [0.0]
    for i in range(1, len(P)):
        L.append(L[-1] + (P[i] - P[i - 1]).length)
    total = L[-1]
    print("DORSO", len(P), "pontos, comprimento %.2f" % total)
    spk = plain_mat("placas_amarelas", "#f6c21c", 0.45)
    count = 10
    for i in range(count):
        t = (i + 0.6) / (count + 0.2)
        s_ = t * total
        j = max(1, next(k for k in range(len(L)) if L[k] >= s_) if s_ < total else len(L) - 1)
        p, nrm = path[j]
        nrm = nrm.normalized()
        size = 0.24 * (1 - 0.6 * t) + 0.03            # maiores nas costas, pequenas na ponta da cauda
        bm = bmesh.new()
        # placa = pirâmide de 4 lados achatada (losango visto de trás)
        base = [Vector((0, -size * 0.55, 0)), Vector((size * 0.12, 0, 0)), Vector((0, size * 0.55, 0)),
                Vector((-size * 0.12, 0, 0))]
        tip = Vector((0, 0, size))
        nxt = P[min(j + 3, len(P) - 1)] - P[max(j - 3, 0)]
        tan = (nxt - nrm * nxt.dot(nrm)).normalized()   # ao longo do caminho
        side_ = tan.cross(nrm)
        R = Matrix((side_, tan, nrm)).transposed()
        vs = [bm.verts.new(p - nrm * size * 0.25 + R @ b) for b in base]
        vt = bm.verts.new(p - nrm * size * 0.25 + R @ tip)
        for k in range(4):
            bm.faces.new((vs[k], vs[(k + 1) % 4], vt))
        bm.faces.new(list(reversed(vs)))
        o = new_obj(f"placa{i}", bm, spk)
        bv = o.modifiers.new("b", "BEVEL")
        bv.width = size * 0.06
        bv.segments = 2
        extras.append(o)

# ------------------------------------------------------------------ UVs e cozedura de posição/normal
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004)
bpy.ops.object.mode_set(mode="OBJECT")

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 1
sc.cycles.device = "CPU"
mat = bpy.data.materials.new("bake")
mat.use_nodes = True
nt = mat.node_tree
for nd in list(nt.nodes):
    nt.nodes.remove(nd)
outn = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission")
geo = nt.nodes.new("ShaderNodeNewGeometry")
nt.links.new(em.outputs[0], outn.inputs[0])
tex = nt.nodes.new("ShaderNodeTexImage")
ob.data.materials.clear()
ob.data.materials.append(mat)


def bake(socket):
    img = bpy.data.images.new("b", TEX, TEX, float_buffer=True, alpha=True)
    img.generated_color = (0, 0, 0, 0)
    tex.image = img
    nt.nodes.active = tex
    nt.links.new(geo.outputs[socket], em.inputs[0])
    bpy.ops.object.bake(type="EMIT", margin=6, use_clear=True)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(TEX, TEX, 4)
    return a


posA = bake("Position")
nrmA = bake("Normal")
cover = np.abs(posA[..., :3]).sum(-1) > 1e-6
pos = posA[..., :3]
nrm = nrmA[..., :3]
nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-6)

# ------------------------------------------------------------------ projeção da ficha
from PIL import Image
ref = np.asarray(Image.open(ref_path).convert("RGB")).astype(np.float32) / 255.0
boxes = json.load(open(boxes_path))
mco = np.array([v.co[:] for v in me.vertices])
mn, mx = mco.min(0), mco.max(0)

# vista: (caixa, eixo do ecrã (função de pos), profundidade (menor = mais perto), direção para a câmara)
views = {
    "frente": ("frente", lambda P: P[..., 0], lambda P: P[..., 1], np.array([0, -1, 0])),
    "costas": ("costas", lambda P: -P[..., 0], lambda P: -P[..., 1], np.array([0, 1, 0])),
    "ladoE": ("lado", lambda P: -P[..., 1], lambda P: P[..., 0], np.array([-1, 0, 0])),
    "ladoD": ("lado", lambda P: -P[..., 1], lambda P: -P[..., 0], np.array([1, 0, 0])),
}
if name == "dino":
    views.pop("costas")          # na ficha a vista de costas do Dino é 3/4; o dorso vem das vistas de lado

acc = np.zeros(pos.shape[:2] + (3,), np.float32)
wsum = np.zeros(pos.shape[:2], np.float32)
best_w = np.zeros(pos.shape[:2], np.float32)
best_c = np.zeros(pos.shape[:2] + (3,), np.float32)
refi = (ref * 255).astype(int)
bgmask = ((refi[..., 2] - refi[..., 0]) > 110) & ((refi[..., 2] - refi[..., 1]) > 60)
pts = pos[cover]
sub = pts[:: max(1, len(pts) // 60000)]
for vn, (row, hfun, dfun, todir) in views.items():
    x0, y0, x1, y1 = boxes[f"{name}/{row}"]
    s0 = (y1 - y0) / (mx[2] - mn[2])
    h_all = hfun(mco)
    hc = (h_all.min() + h_all.max()) / 2
    if row == "lado":          # nas vistas de lado, a cara (ponta da frente) encosta ao lado direito da caixa
        hc = h_all.max() - (x1 - x0) / (2 * s0)
    # afinar o encaixe (escala e deslocamento) pela sobreposição das silhuetas
    pad = 12
    cell = ~bgmask[y0 - pad:y1 + pad, x0 - pad:x1 + pad]
    best = (-1, s0, 0.0, 0.0)
    if name != "dino":
        hs, zs = hfun(sub), sub[:, 2]
        for ks in np.linspace(0.94, 1.06, 13):
            s_ = s0 * ks
            for dx in (range(-20, 21, 2) if row == "lado" else range(-8, 9, 2)):
                for dy in range(-6, 7, 2):
                    uu = np.round((x0 + x1) / 2 + (hs - hc) * s_ + dx - (x0 - pad)).astype(int)
                    vv = np.round(y1 - (zs - mn[2]) * s_ + dy - (y0 - pad)).astype(int)
                    ok_ = (uu >= 0) & (vv >= 0) & (uu < cell.shape[1]) & (vv < cell.shape[0])
                    mk = np.zeros_like(cell)
                    mk[vv[ok_], uu[ok_]] = True
                    mk = ndimage.binary_closing(mk, iterations=2)
                    iou = (mk & cell).sum() / max((mk | cell).sum(), 1)
                    if iou > best[0]:
                        best = (iou, s_, dx, dy)
        print("ENCAIXE", name, vn, "IoU=%.3f escala=%.3f dx=%d dy=%d" % (best[0], best[1] / s0, best[2], best[3]))
    _, s, ddx, ddy = best
    u = (x0 + x1) / 2 + (hfun(pos) - hc) * s + ddx
    v = y1 - (pos[..., 2] - mn[2]) * s + ddy
    dep = dfun(pos)
    ui, vi = np.round(u).astype(int), np.round(v).astype(int)
    ok = cover & (ui >= 0) & (vi >= 0) & (ui < ref.shape[1]) & (vi < ref.shape[0])
    zb = np.full(ref.shape[:2], np.inf, np.float32)
    np.minimum.at(zb, (vi[ok], ui[ok]), dep[ok])
    zb = ndimage.grey_erosion(np.where(np.isinf(zb), 1e9, zb), size=3)
    vis = np.zeros_like(ok)
    vis[ok] = dep[ok] <= zb[vi[ok], ui[ok]] + 0.03
    if name != "dino":       # amostra que cai no fundo azul não conta
        onbg = np.zeros_like(ok)
        onbg[ok] = ndimage.binary_dilation(bgmask, iterations=1)[vi[ok], ui[ok]]
        vis &= ~onbg
    cosv = (nrm @ todir).clip(0, 1)
    w = np.where(vis, cosv ** 24, 0).astype(np.float32)
    col = np.stack([ndimage.map_coordinates(ref[..., c], [v.ravel(), u.ravel()], order=1, mode="nearest")
                    .reshape(u.shape) for c in range(3)], -1)
    acc += col * w[..., None]
    wsum += w
    wb = np.where(vis, cosv + 0.01, cosv * 0.001)
    upd = wb > best_w
    best_w[upd] = wb[upd]
    best_c[upd] = col[upd]
col = acc / np.maximum(wsum, 1e-6)[..., None]
if name == "dino":     # amarelo das placas da ficha pintado no corpo -> azul do corpo (as placas são peças à parte)
    yel = (col[..., 0] > 0.55) & (col[..., 1] > 0.45) & (col[..., 2] < 0.4) & (pos[..., 2] < 0.3)
    blue = np.median(col[cover & (col[..., 2] > 0.6) & (col[..., 0] < 0.2)], axis=0)
    col[yel] = blue
if name == "gaviao":   # as penas de trás vêm com uma forma diferente da ficha: pintar em degradê limpo
    rel = pos - np.array([0, 0.1, -0.2])
    dist = np.linalg.norm(rel, axis=-1)
    feather = cover & (pos[..., 2] > -0.72) & (pos[..., 2] < -0.02) & (pos[..., 1] > 0.08) & \
        ((np.abs(pos[..., 0]) > 0.3) | (pos[..., 1] > 0.28))
    t = ((dist - 0.25) / 0.55).clip(0, 1)[..., None]
    c0, c1, c2 = np.array([0.20, 0.09, 0.06]), np.array([0.45, 0.12, 0.10]), np.array([0.93, 0.90, 0.86])
    grad = np.where(t < 0.75, c0 + (c1 - c0) * (t / 0.75), c1 + (c2 - c1) * ((t - 0.75) / 0.25))
    col[feather] = grad[feather]
# texels que nenhuma vista vê bem (topo das orelhas, entre os braços) herdam a cor do vizinho conhecido;
# o mesmo espalha a cor para fora das ilhas (evita riscas nas costuras)
mask = cover & (wsum > 0.002)
idx = ndimage.distance_transform_edt(~mask, return_distances=False, return_indices=True)
col = col[idx[0], idx[1]]
img8 = (col.clip(0, 1) * 255).astype(np.uint8)
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
png = os.path.abspath(out).replace(".glb", "_cor.png")
Image.fromarray(img8).transpose(Image.FLIP_TOP_BOTTOM).save(png)

# ------------------------------------------------------------------ material final e exportação
ob.data.materials.clear()
fm = bpy.data.materials.new(f"{name}_pintado")
fm.use_nodes = True
b = fm.node_tree.nodes["Principled BSDF"]
t = fm.node_tree.nodes.new("ShaderNodeTexImage")
t.image = bpy.data.images.load(png)
fm.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.6
ob.data.materials.append(fm)
for o in extras:
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
bpy.ops.object.select_all(action="DESELECT")
ob.select_set(True)
for o in extras:
    o.select_set(True)
ob.name = name
bpy.ops.export_scene.gltf(filepath=os.path.abspath(out), export_format="GLB", use_selection=True)
print("PINTADO", name, "cobertura", round(float(cover.mean()), 3), "->", out)
