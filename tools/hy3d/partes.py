"""Separa um piloto em PARTES LÓGICAS (cabeça, braços, mangas, casaco, faixa, calções, pernas…).
Cada parte tem um núcleo seguro (cor da ficha + posição, encolhido 2 anéis); o resto decide-se por
corte mínimo em grafo em que cortar numa dobra côncava é quase grátis e cortar em zona lisa é caro.
Assim as fronteiras caem nas costuras do próprio modelo e nenhuma parte come a vizinha.
Uso: python3 partes.py <entrada.blend> <objeto> <rotulos_cor.txt> <saida.txt>"""
import math
import sys

import bpy
import bmesh  # noqa
import maxflow
import numpy as np

src, objname, colf, out = sys.argv[1:5]
LAM = float(sys.argv[5]) if len(sys.argv) > 5 else 4.0
bpy.ops.wm.open_mainfile(filepath=src)
o = bpy.data.objects[objname]
bm = bmesh.new()
bm.from_mesh(o.data)
bm.transform(o.matrix_world)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.faces.ensure_lookup_table()
bm.normal_update()
F = len(bm.faces)
fc = np.array([f.calc_center_median()[:] for f in bm.faces])
x, y, z = fc.T
ax = np.abs(x)
c = np.array([int(v) for v in open(colf).read().strip()])   # 0 pelo 1 kimono 2 faixa 3 sobrancelhas 4 orelha

NOMES = ["cabeca", "orelha_dentro_esq", "orelha_dentro_dir", "sobrancelha_esq", "sobrancelha_dir", "peito",
         "casaco", "manga_esq", "manga_dir", "faixa", "calcoes", "braco_esq", "braco_dir", "perna_esq", "perna_dir"]
COR = [0, 4, 4, 3, 3, 0, 1, 1, 1, 2, 1, 0, 0, 0, 0]
NL = len(NOMES)
E = x > 0      # lado esquerdo da personagem (olha para -Y)

# vizinhança e custo de corte
edges, W, lens = [], [], []
for e in bm.edges:
    lf = e.link_faces
    if len(lf) != 2:
        continue
    a, b = lf
    ang = a.normal.angle(b.normal, 0.0)
    conc = (b.calc_center_median() - a.calc_center_median()).dot(a.normal) > 1e-6
    d = math.degrees(ang)
    g = 1.0
    if conc:
        g = 0.03 if d > 35 else 0.1 if d > 20 else 0.4 if d > 10 else 1.0
    L = e.calc_length()
    lens.append(L)
    edges.append((a.index, b.index))
    W.append(L * g)
edges = np.array(edges)
W = np.array(W) / np.mean(lens) * LAM
adj = [[] for _ in range(F)]
for a, b in edges:
    adj[a].append(b)
    adj[b].append(a)


def erode(mask, k=2):
    m = mask.copy()
    for _ in range(k):
        m2 = m.copy()
        for f in np.where(m)[0]:
            if any(not m[g] for g in adj[f]):
                m2[f] = False
        m = m2
    return m


core = [erode(c == k) for k in range(5)]
S = {  # núcleos seguros
    "cabeca": core[0] & (z > 0.40),
    "orelha_dentro_esq": (c == 4) & E, "orelha_dentro_dir": (c == 4) & ~E,
    "sobrancelha_esq": (c == 3) & E, "sobrancelha_dir": (c == 3) & ~E,
    "peito": core[0] & (z > -0.05) & (z < 0.28) & (ax < 0.18) & (y < 0),
    "casaco": core[1] & (z > -0.52) & (z < 0.10) & (ax < 0.17),
    "manga_esq": core[1] & E & (ax > 0.36) & (z > -0.15), "manga_dir": core[1] & ~E & (ax > 0.36) & (z > -0.15),
    "faixa": core[2] & (z < 0.0),
    "calcoes": core[1] & (z > -0.77) & (z < -0.67) & (ax < 0.33),
    "braco_esq": core[0] & E & (ax > 0.45) & (z < -0.10) & (z > -0.55),
    "braco_dir": core[0] & ~E & (ax > 0.45) & (z < -0.10) & (z > -0.55),
    "perna_esq": core[0] & E & (z < -0.86), "perna_dir": core[0] & ~E & (z < -0.86),
}
def dilate(mask, k):
    m = mask.copy()
    for _ in range(k):
        m2 = m.copy()
        for f in np.where(m)[0]:
            m2[adj[f]] = True
        m = m2
    return m


# à volta das sobrancelhas e do interior das orelhas a cabeça não tem núcleo: decide a forma (bordas do bloco)
perto = dilate((c == 3) | (c == 4), 5)
S["cabeca"] = S["cabeca"] & ~perto
POS = {  # onde cada parte PODE existir (lógica do corpo)
    "cabeca": z > 0.08, "orelha_dentro_esq": (z > 0.70) & E, "orelha_dentro_dir": (z > 0.70) & ~E,
    "sobrancelha_esq": (z > 0.42) & E, "sobrancelha_dir": (z > 0.42) & ~E,
    "peito": (z > -0.2) & (z < 0.32) & (ax < 0.25),
    "casaco": (z > -0.70) & (z < 0.25) & ~((z > -0.12) & (((ax > 0.29) & (y > 0)) | (ax > 0.37))), "manga_esq": E & (ax > 0.18) & (z > -0.25) & (z < 0.28),
    "manga_dir": ~E & (ax > 0.18) & (z > -0.25) & (z < 0.28),
    "faixa": (z > -0.75) & (z < -0.18), "calcoes": (z > -0.85) & (z < -0.40),
    "braco_esq": E & (ax > 0.30) & (z < 0.20), "braco_dir": ~E & (ax > 0.30) & (z < 0.20),
    "perna_esq": E & (z < -0.70), "perna_dir": ~E & (z < -0.70),
}
INF = 1e4
D = np.zeros((F, NL))
for k, n in enumerate(NOMES):
    D[~POS[n], k] = INF
    D[c != COR[k], k] += 0.15            # leve preferência pela cor da ficha
    for cc in range(5):                   # núcleo claro de outra cor: essa parte não o pode comer
        if cc != COR[k] and COR[k] not in (3, 4):   # (sobrancelhas e orelhas são finas: decide a forma)
            D[core[cc], k] += 3.0
seed = -np.ones(F, int)
for k, n in enumerate(NOMES):
    s = S[n] & POS[n]
    D[s, :] = INF
    D[s, k] = 0
    seed[s] = k
# simetria: cada face decide junto com a sua gémea do outro lado (corrige erros de cor só de um lado)
from scipy.spatial import cKDTree
dist, mir = cKDTree(fc).query(fc * np.array([-1, 1, 1]))
okm = dist < 0.03
perm = list(range(NL))
for n in NOMES:
    if n.endswith("_esq"):
        i_, j_ = NOMES.index(n), NOMES.index(n[:-4] + "_dir")
        perm[i_], perm[j_] = j_, i_
Dm = D[mir][:, perm]
D = np.where(okm[:, None], np.minimum((D + Dm) / 2, np.maximum(D, Dm)), D)
seed = np.where(D.min(1) == 0, D.argmin(1), -1) * (np.sort(D, 1)[:, 1] >= INF / 2) + (-1) * (np.sort(D, 1)[:, 1] < INF / 2)
print("NUCLEOS", {n: int((seed == k).sum()) for k, n in enumerate(NOMES)})

lab = D.argmin(1)


def energy(l):
    return D[np.arange(F), l].sum() + W[l[edges[:, 0]] != l[edges[:, 1]]].sum()


for it in range(5):
    changed = False
    for al in range(NL):
        g = maxflow.Graph[float]()
        nd = g.add_nodes(F)
        for p in range(F):
            g.add_tedge(nd[p], D[p, al], 1e9 if lab[p] == al else D[p, lab[p]])
        for (p, q), w in zip(edges, W):
            lp, lq = lab[p], lab[q]
            vpa, vaq = w * (lp != al), w * (al != lq)
            if lp == lq:
                g.add_edge(nd[p], nd[q], vpa, vaq)
            else:
                a = g.add_nodes(1)[0]
                g.add_edge(nd[p], a, vpa, vpa)
                g.add_edge(a, nd[q], vaq, vaq)
                g.add_tedge(a, 0, w)
        g.maxflow()
        seg = np.array([g.get_segment(nd[p]) for p in range(F)])
        new = np.where(seg == 1, al, lab)
        if energy(new) < energy(lab) - 1e-6:
            lab, changed = new, True
    print("ENERGIA", it, round(energy(lab), 1))
    if not changed:
        break

# cada parte = uma só peça: pedaços soltos vão para o vizinho que mais os rodeia
for _ in range(4):
    seen = np.zeros(F, bool)
    comps = {k: [] for k in range(NL)}
    for f0 in range(F):
        if seen[f0]:
            continue
        comp, st = [], [f0]
        seen[f0] = True
        while st:
            f = st.pop()
            comp.append(f)
            for h in adj[f]:
                if not seen[h] and lab[h] == lab[f0]:
                    seen[h] = True
                    st.append(h)
        comps[lab[f0]].append(comp)
    moved = 0
    for k, cl in comps.items():
        cl.sort(key=len, reverse=True)
        for comp in cl[1:]:
            cs = set(comp)
            nb = [lab[h] for f in comp for h in adj[f] if h not in cs]
            if nb:
                lab[comp] = np.bincount(nb, minlength=NL).argmax()
                moved += len(comp)
    if not moved:
        break
# alisar fronteiras: entre pares de partes vizinhas, uma face troca se a maioria dos vizinhos é da outra
PARES = [("peito", "casaco"), ("cabeca", "peito"), ("faixa", "casaco"), ("faixa", "calcoes"), ("casaco", "calcoes"),
         ("sobrancelha_esq", "cabeca"), ("sobrancelha_dir", "cabeca"), ("manga_esq", "casaco"), ("manga_dir", "casaco"),
         ("braco_esq", "manga_esq"), ("braco_dir", "manga_dir"), ("perna_esq", "calcoes"), ("perna_dir", "calcoes")]
par = {}
for a_, b_ in PARES:
    ia, ib = NOMES.index(a_), NOMES.index(b_)
    par.setdefault(ia, set()).add(ib)
    par.setdefault(ib, set()).add(ia)
for it in range(8):
    new = lab.copy()
    for f in range(F):
        if seed[f] >= 0:
            continue
        nb = [lab[h] for h in adj[f]]
        for o_ in par.get(lab[f], ()):
            if nb.count(o_) >= 2 and D[f, o_] < INF / 2:
                new[f] = o_
                break
    if (new == lab).all():
        break
    lab = new
print("PARTES", {n: int((lab == k).sum()) for k, n in enumerate(NOMES)})
open(out, "w").write(",".join(map(str, lab)))
