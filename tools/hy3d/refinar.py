"""Afina a divisão por zonas de um piloto: corte em grafo (alpha-expansion) que junta
(1) os votos de cor da ficha em cada face e (2) a forma do modelo: cortar a peça numa dobra côncava
(fim da manga, barra do kimono, borda da faixa) é barato; cortar numa zona lisa é caro.
Também aplica regras lógicas (kimono não sobe à cabeça, faixa só na cintura ou nas sobrancelhas…).
Uso: python3 tools/hy3d/refinar.py <entrada.blend> <objeto> <votos.npz> <saida_rotulos.txt> [lambda]"""
import math
import sys

import bpy
import bmesh  # noqa
import maxflow
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

src, objname, votes_path, out_path = sys.argv[1:5]
LAM = float(sys.argv[5]) if len(sys.argv) > 5 else 1.5

bpy.ops.wm.open_mainfile(filepath=src)
o = bpy.data.objects[objname]
mw = o.matrix_world
bm = bmesh.new()
bm.from_mesh(o.data)
bm.transform(mw)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)   # a ordem das faces não muda
bm.faces.ensure_lookup_table()
bm.normal_update()
F = len(bm.faces)
fc = np.array([f.calc_center_median()[:] for f in bm.faces])
fn = np.array([f.normal[:] for f in bm.faces])
area = np.array([f.calc_area() for f in bm.faces])

# votos da cor (por face), alinhados pelo centro das faces
d = np.load(votes_path)
kd = KDTree(len(d["fc"]))
for i, p in enumerate(d["fc"]):
    kd.insert(p, i)
kd.balance()
idx = np.array([kd.find(p)[1] for p in fc])
V = d["votes"][idx]
names = list(d["names"])
# zonas: 0 pelo, 1 kimono, 2 escuro (faixa + sobrancelhas), 3 orelha (interior)
NL = 4
P = np.zeros((F, NL))
P[:, 0] = V[:, names.index("pelo")] + V[:, names.index("focinho")]
P[:, 1] = V[:, names.index("kimono")]
P[:, 2] = V[:, names.index("faixa_olhos")]
P[:, 3] = V[:, names.index("orelha")] if "orelha" in names else 0
tot = P.sum(1, keepdims=True)
prob = np.where(tot > 0, (P + 0.02 * tot + 1e-6) / (tot * (1 + 0.02 * NL) + NL * 1e-6), 1 / NL)
D = -np.log(prob)
lab0 = P.argmax(1)

# ---- regras lógicas (alturas tiradas dos próprios votos)
z = fc[:, 2]
Z_HEAD = float(sys.argv[6]) if len(sys.argv) > 6 else 0.3   # abaixo do queixo / acima da gola
z_kimono_top = Z_HEAD
zd = z[(lab0 == 2) & (z < Z_HEAD)]
belt_lo, belt_hi = np.percentile(zd, 2), np.percentile(zd, 98)
if len(sys.argv) > 9:
    belt_lo, belt_hi = [float(v) for v in sys.argv[9].split(",")]
z_head = Z_HEAD
INF = 50.0
D[z > z_kimono_top, 1] += INF                       # kimono não sobe à cabeça
R = [float(v) for v in (sys.argv[8].split(",") if len(sys.argv) > 8 else "0.45,-0.1,-0.68,0.4".split(","))]
D[(np.abs(fc[:, 0]) > R[0]) & (z < R[1]), 1] += INF      # mãos: só pelo (as mangas acabam no cotovelo)
D[z < R[2], 1] += INF                                     # pés: só pelo (as calças acabam antes)
dark_ok = (z > R[3]) | ((z > belt_lo - 0.03) & (z < belt_hi + 0.03))
D[~dark_ok, 2] += INF                                       # escuro só na faixa e na cara
D[~((z > 0.68) & (np.abs(fc[:, 0]) > 0.25)), 3] += INF       # orelha só nas orelhas
print("REGRAS topo do kimono z=%.2f, faixa z=[%.2f, %.2f]" % (z_kimono_top, belt_lo, belt_hi))

# ---- vizinhança com custo de corte pela forma
edges, W = [], []
lens = []
for e in bm.edges:
    lf = e.link_faces
    if len(lf) != 2:
        continue
    a, b = lf[0].index, lf[1].index
    n1, n2 = lf[0].normal, lf[1].normal
    ang = n1.angle(n2, 0.0)
    c1, c2 = Vector(fc[a]), Vector(fc[b])
    concave = (c2 - c1).dot(n1) > 1e-6
    L = e.calc_length()
    lens.append(L)
    # dobra côncava acentuada -> corte barato; liso ou convexo -> corte caro
    f = 0.12 if (concave and ang > math.radians(28)) else (0.4 if concave and ang > math.radians(15) else 1.0)
    edges.append((a, b))
    W.append(L * f)
W = np.array(W) / np.mean(lens) * LAM
edges = np.array(edges)


def energy(l):
    return D[np.arange(F), l].sum() + W[l[edges[:, 0]] != l[edges[:, 1]]].sum()


lab = np.where(D.argmin(1) >= 0, D.argmin(1), 0)
print("ENERGIA inicial %.1f" % energy(lab))
for it in range(4):
    changed = False
    for alpha in range(NL):
        g = maxflow.Graph[float]()
        nodes = g.add_nodes(F)
        for p in range(F):
            if lab[p] == alpha:
                g.add_tedge(nodes[p], D[p, alpha], 1e9)
            else:
                g.add_tedge(nodes[p], D[p, alpha], D[p, lab[p]])
        for (p, q), w in zip(edges, W):
            lp, lq = lab[p], lab[q]
            vpa = w * (lp != alpha)
            vaq = w * (alpha != lq)
            if lp == lq:
                g.add_edge(nodes[p], nodes[q], vpa, vaq)
            else:
                a = g.add_nodes(1)[0]
                g.add_edge(nodes[p], a, vpa, vpa)
                g.add_edge(a, nodes[q], vaq, vaq)
                g.add_tedge(a, 0, w)
        g.maxflow()
        seg = np.array([g.get_segment(nodes[p]) for p in range(F)])
        new = np.where(seg == 1, alpha, lab)
        if energy(new) < energy(lab) - 1e-6:
            lab = new
            changed = True
    print("ENERGIA volta %d: %.1f" % (it + 1, energy(lab)))
    if not changed:
        break

# ---- ilhas pequenas (< 30 faces) passam para a zona que as rodeia
adj = [[] for _ in range(F)]
for a, b in edges:
    adj[a].append(b)
    adj[b].append(a)
for it in range(3):
    seen = np.zeros(F, bool)
    for f0 in range(F):
        if seen[f0]:
            continue
        comp, st = [], [f0]
        seen[f0] = True
        while st:
            f = st.pop()
            comp.append(f)
            for g_ in adj[f]:
                if not seen[g_] and lab[g_] == lab[f0]:
                    seen[g_] = True
                    st.append(g_)
        if len(comp) < 30:
            ring = [lab[g_] for f in comp for g_ in adj[f] if lab[g_] != lab[f0]]
            if ring:
                lab[comp] = np.bincount(ring).argmax()

# ---- rótulos finais: 0 pelo, 1 kimono, 2 faixa, 3 sobrancelhas, 4 orelhas_dentro
out = lab.copy()
out[(lab == 2) & (z > R[3])] = 3
out[lab == 3] = 4
# reforço pela forma: as orelhas são o que sai do "ovo" da cabeça no topo; o interior é a parte virada à frente
HE = [float(v) for v in (sys.argv[7].split(",") if len(sys.argv) > 7 else "0,0.045,0.6,0.56,0.4,0.3".split(","))]
e_ = ((fc[:, 0] - HE[0]) / HE[3]) ** 2 + ((fc[:, 1] - HE[1]) / HE[4]) ** 2 + ((fc[:, 2] - HE[2]) / HE[5]) ** 2
ear = (e_ > 1.12) & (z > 0.68) & (np.abs(fc[:, 0]) > 0.25) & (lab != 2)
# concavidade de cada face (média das dobras à volta, alisada): a concha é côncava, a borda é convexa
conc = np.zeros(F)
cnt_ = np.zeros(F)
for e in bm.edges:
    lf = e.link_faces
    if len(lf) == 2:
        a_, b_ = lf[0].index, lf[1].index
        sgn = 1.0 if (Vector(fc[b_]) - Vector(fc[a_])).dot(lf[0].normal) > 0 else -1.0
        v_ = sgn * lf[0].normal.angle(lf[1].normal, 0.0)
        conc[a_] += v_; conc[b_] += v_; cnt_[a_] += 1; cnt_[b_] += 1
conc /= np.maximum(cnt_, 1)
for it in range(4):
    conc = np.array([(conc[f] + sum(conc[g_] for g_ in adj[f])) / (1 + len(adj[f])) for f in range(F)])
out[out == 4] = 0
inner = ear & (fn[:, 1] < -0.3) & (conc > -0.03)
# só a maior mancha de cada lado, e sem buracos
for side in (1, -1):
    cand = set(np.where(inner & (side * fc[:, 0] > 0))[0].tolist())
    best = []
    seen = set()
    for f0 in cand:
        if f0 in seen:
            continue
        comp, st = [], [f0]
        seen.add(f0)
        while st:
            f = st.pop(); comp.append(f)
            for g_ in adj[f]:
                if g_ in cand and g_ not in seen:
                    seen.add(g_); st.append(g_)
        if len(comp) > len(best):
            best = comp
    out[best] = 4
for it in range(8):   # cresce pela concha, mas pára na borda (convexa) e no que não está virado para a frente
    grow = [f for f in np.where(ear & (fn[:, 1] < -0.2) & (conc > -0.09))[0]
            if out[f] != 4 and sum(1 for g_ in adj[f] if out[g_] == 4) >= 1]
    out[grow] = 4
inner = out == 4
print("ORELHAS lóbulos=%d interior=%d" % (ear.sum(), inner.sum()))
cnt = np.bincount(out, minlength=5)
print("ZONAS pelo=%d kimono=%d faixa=%d sobrancelhas=%d orelhas_dentro=%d" % tuple(cnt))
open(out_path, "w").write("".join(str(x) for x in out))
