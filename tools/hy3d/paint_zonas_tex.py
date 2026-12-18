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

# ------------------------------------------------------------------ zonas de cor (paleta tirada da ficha)
from PIL import Image
ref8 = np.asarray(Image.open(ref_path).convert("RGB"))
boxes = json.load(open(boxes_path))
mco = np.array([v.co[:] for v in me.vertices])
mn, mx = mco.min(0), mco.max(0)
def to_lab(rgb):
    c = rgb.astype(np.float32) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    L = 116 * f[..., 1] - 16
    return np.stack([L * 0.45, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)  # luz pesa menos


PALETAS = {   # zona: [cor final, tons de sombra/luz da mesma zona tirados da ficha...]
    "kuma": {"pelo": ["#b65032", "#9a4027", "#7b301f", "#591f16", "#d47553", "#815765"],
             "kimono": ["#e6e2ee", "#cdc5e5", "#aba1d1", "#847cbb", "#55549f"],
             "faixa_olhos": ["#1e1a34", "#190a13", "#3c3360"],
             "focinho": ["#f0dccd", "#eba789"]},
    "dino": {"pele": ["#104fde", "#0637c2", "#042197", "#2567f3", "#357dfb", "#476cd9"],
             "barriga": ["#71a3ea"], "bone": ["#f4bd3d", "#e8a626", "#af6326", "#f8dd90"],
             "oculos": ["#e61977"], "escuro": ["#231031"], "boca": ["#6e294f"],
             "dentes_garras": ["#e8e6f2", "#cfd0eb", "#a68894"]},
    "gaviao": {"cabedal": ["#6e3326", "#652c24", "#814039", "#8f5a5e"], "castanho_escuro": ["#3a222f", "#533d55"],
               "penas_brancas": ["#ece6e8", "#dcc9cf", "#ac9cb9", "#7a729f"], "bico_patas": ["#eca828", "#e6b477"],
               "latao": ["#c07a26", "#b96e1e"], "preto": ["#241014", "#260e12"], "alcas": ["#ba826d"]},
    "coxinha": {"massa": ["#f49a38", "#de7c29", "#b65c23", "#f8b366", "#f8d09a"],
                "branco": ["#e9e6f0", "#bfb8dc", "#e4deed", "#9b9bc8", "#6f76ae"], "olhos": ["#3f1f1a", "#6d5562"],
                "tenis": ["#1b785e", "#15534e"], "boca": ["#7a2328"], "lingua": ["#e86a80", "#c19990"]},
    "cria": {"pele": ["#ac503e", "#682527", "#cb7878"], "vermelho": ["#c8152f", "#bd0e2d", "#e01c3b", "#90262c"],
             "preto": ["#211933", "#3a345b", "#6b6197"], "branco": ["#e4e0ef", "#c1b2d8", "#9b8dbc", "#dbd4f0"],
             "ouro": ["#e5a129"]},
}
names_ = list(PALETAS[name].keys())


def hx2rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


pal = np.array([hx2rgb(v[0]) for v in PALETAS[name].values()], np.float32)
tones = [(zi, hx2rgb(h)) for zi, v in enumerate(PALETAS[name].values()) for h in v]
tone_zone = np.array([z for z, _ in tones])
cent = to_lab(np.array([c for _, c in tones], np.float32))
NZ = len(names_)
UP = 4
refi = ref8.astype(int)
bgmask = ((refi[..., 2] - refi[..., 0]) > 110) & ((refi[..., 2] - refi[..., 1]) > 60)


def zone_img(row):
    """Classifica cada píxel da vista (ampliada 4x, bordas suaves) na zona de cor mais próxima; tira o ruído."""
    x0, y0, x1, y1 = boxes[f"{name}/{row}"]
    x0, y0, x1, y1 = x0 - 8, y0 - 8, x1 + 8, y1 + 8
    crop = Image.fromarray(ref8[y0:y1, x0:x1]).resize(((x1 - x0) * UP, (y1 - y0) * UP), Image.LANCZOS)
    lab_px = to_lab(np.asarray(crop))
    Z = tone_zone[np.argmin(((lab_px[..., None, :] - cent[None, None]) ** 2).sum(-1), -1)]
    best = np.zeros(Z.shape, np.float32)
    out_ = Z.copy()
    for k in range(NZ):
        c_ = ndimage.uniform_filter((Z == k).astype(np.float32), 2 * UP + 1)
        upd = c_ > best
        best[upd] = c_[upd]
        out_[upd] = k
    if name != "dino":
        bgz = np.asarray(Image.fromarray(bgmask[y0:y1, x0:x1].astype(np.uint8) * 255)
                         .resize(((x1 - x0) * UP, (y1 - y0) * UP), Image.NEAREST)) > 127
        out_[bgz] = -1
    return out_, (x0, y0)


zimgs = {r: zone_img(r) for r in ["frente", "lado", "costas"]}
views = {
    "frente": ("frente", lambda P: P[..., 0], lambda P: P[..., 1], np.array([0, -1, 0])),
    "costas": ("costas", lambda P: -P[..., 0], lambda P: -P[..., 1], np.array([0, 1, 0])),
    "ladoE": ("lado", lambda P: -P[..., 1], lambda P: P[..., 0], np.array([-1, 0, 0])),
    "ladoD": ("lado", lambda P: -P[..., 1], lambda P: -P[..., 0], np.array([1, 0, 0])),
}
if name == "dino":
    views.pop("costas")
votes = np.zeros(pos.shape[:2] + (NZ,), np.float32)
pts = pos[cover]
sub = pts[:: max(1, len(pts) // 60000)]
for vn, (row, hfun, dfun, todir) in views.items():
    x0, y0, x1, y1 = boxes[f"{name}/{row}"]
    s0 = (y1 - y0) / (mx[2] - mn[2])
    h_all = hfun(mco)
    hc = (h_all.min() + h_all.max()) / 2
    if row == "lado":
        hc = h_all.max() - (x1 - x0) / (2 * s0)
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
    _, s, ddx, ddy = best
    u = (x0 + x1) / 2 + (hfun(pos) - hc) * s + ddx
    v = y1 - (pos[..., 2] - mn[2]) * s + ddy
    dep = dfun(pos)
    ui, vi = np.round(u).astype(int), np.round(v).astype(int)
    ok = cover & (ui >= 0) & (vi >= 0) & (ui < ref8.shape[1]) & (vi < ref8.shape[0])
    zb = np.full(ref8.shape[:2], 1e9, np.float32)
    np.minimum.at(zb, (vi[ok], ui[ok]), dep[ok])
    zb = ndimage.grey_erosion(zb, size=3)
    vis = np.zeros_like(ok)
    vis[ok] = dep[ok] <= zb[vi[ok], ui[ok]] + 0.03
    zimg, (ox, oy) = zimgs[row]
    zu = np.round((u - ox) * UP).astype(int)
    zv = np.round((v - oy) * UP).astype(int)
    inz = vis & (zu >= 0) & (zv >= 0) & (zu < zimg.shape[1]) & (zv < zimg.shape[0])
    Zt = np.full(pos.shape[:2], -1)
    Zt[inz] = zimg[zv[inz], zu[inz]]
    good = inz & (Zt >= 0)
    cosv = (nrm @ todir).clip(0, 1)
    w = cosv ** 24 + 1e-6
    gi = np.nonzero(good)
    np.add.at(votes, (gi[0], gi[1], Zt[good]), w[good])
zone = votes.argmax(-1)
known = cover & (votes.max(-1) > 0)
if name == "dino":   # as placas amarelas são peças à parte: amarelo no corpo passa a pele
    zone[(zone == names_.index("bone")) & (pos[..., 2] < 0.3)] = names_.index("pele")
# manchas pequenas (brilhos e reflexos da ficha que caíram noutra zona) saem: ficam com a cor à volta
MINA = 220
for it in range(2):
    for k in range(NZ):
        lab_k, nk = ndimage.label((zone == k) & known)
        if nk == 0:
            continue
        sizes = np.bincount(lab_k.ravel())
        small = np.isin(lab_k, np.nonzero((sizes < MINA) & (np.arange(len(sizes)) > 0))[0])
        known &= ~small
    idx = ndimage.distance_transform_edt(~known, return_distances=False, return_indices=True)
    zone = zone[idx[0], idx[1]]
    known = cover.copy()
col = pal[zone] / 255.0
img8 = (col.clip(0, 1) * 255).astype(np.uint8)
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
png = os.path.abspath(out).replace(".glb", "_cor.png")
Image.fromarray(img8).transpose(Image.FLIP_TOP_BOTTOM).save(png)
Image.fromarray(zone.astype(np.uint8)).transpose(Image.FLIP_TOP_BOTTOM).save(png.replace("_cor.png", "_zonas.png"))
cnt = np.bincount(zone[cover].ravel(), minlength=NZ)
print("ZONAS", name, ", ".join(f"{names_[k]}={list(PALETAS[name].values())[k][0]}:{cnt[k] * 100 / cover.sum():.1f}%" for k in range(NZ)))

# ------------------------------------------------------------------ material final e exportação
ob.data.materials.clear()
fm = bpy.data.materials.new(f"{name}_pintado")
fm.use_nodes = True
b = fm.node_tree.nodes["Principled BSDF"]
t = fm.node_tree.nodes.new("ShaderNodeTexImage")
t.image = bpy.data.images.load(png)
fm.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.6
t.interpolation = "Closest"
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
