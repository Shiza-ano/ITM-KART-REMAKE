"""Reconstrói pilotos do ITM Kart ORIGINAL (Unity) a partir do código ITMElencoHD.cs, só para comparação.
Uso: python3 tools/assets/original_chars.py <pasta Scripts do original> <saida_dir> <id> [<id> ...]
Unity é Y para cima e esquerdo; converte para o Blender com (x, y, z) -> (x, z, y)."""
import math
import os
import re
import sys

import bpy
import numpy as np

src, out_dir = sys.argv[1], sys.argv[2]
ids = [int(x) for x in sys.argv[3:]]
code = open(os.path.join(src, "ITMElencoHD.cs")).read()
mats = {}
for f in ("ITMMateriais.cs", "ITMMateriaisExtra.cs", "ITMMateriaisHD.cs"):
    for k, hexc, liso, metal in re.findall(r'"([A-Za-z0-9_]+)", new DefMaterial\("(#[0-9a-fA-F]{6})", ([0-9.]+)f, ([0-9.]+)f', open(os.path.join(src, f)).read()):
        mats[k] = (hexc, float(liso), float(metal))
NUM = r"(-?[0-9.]+)f"


def euler_unity(rx, ry, rz):
    x, y, z = map(math.radians, (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rz = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    return Ry @ Rx @ Rz


def trs(p, r, s=(1, 1, 1)):
    M = np.eye(4)
    M[:3, :3] = euler_unity(*r) @ np.diag(s)
    M[:3, 3] = p
    return M


def sg(x, p):
    return np.sign(x) * np.abs(x) ** p


def shape(kind, param):
    """(vértices, faces) no espaço local do Unity."""
    if kind in ("Esfera", "CaixaRedonda", "Capsula"):
        nu, nv = 32, 20
        e = 1.0 if kind == "Esfera" else param
        V = []
        for j in range(nv + 1):
            a = -math.pi / 2 + math.pi * j / nv
            for i in range(nu + 1):
                u = 2 * math.pi * i / nu
                cv, sv, cu, su = math.cos(a), math.sin(a), math.cos(u), math.sin(u)
                if kind == "Capsula":
                    y = 0.5 * sv + (0.5 if sv > 0 else -0.5) * (1 if abs(sv) > 1e-9 else 0)
                    V.append((0.5 * cv * cu, y, 0.5 * cv * su))
                else:
                    V.append((0.5 * sg(cv, e) * sg(cu, e), 0.5 * sg(sv, e), 0.5 * sg(cv, e) * sg(su, e)))
        F = []
        w = nu + 1
        for j in range(nv):
            for i in range(nu):
                a = j * w + i
                F.append((a, a + w, a + w + 1, a + 1))
        return np.array(V), F
    if kind == "Cubo":
        V = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]
        F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        return np.array(V, float), F
    if kind in ("Cilindro", "Cone"):
        n = 24
        y0, y1 = (-1.0, 1.0) if kind == "Cilindro" else (0.0, 1.0)
        rt = 0.5 if kind == "Cilindro" else 0.0
        V = [(0.5 * math.cos(2 * math.pi * i / n), y0, 0.5 * math.sin(2 * math.pi * i / n)) for i in range(n)]
        V += [(rt * math.cos(2 * math.pi * i / n), y1, rt * math.sin(2 * math.pi * i / n)) for i in range(n)]
        F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        F.append(tuple(range(n)))
        F.append(tuple(range(2 * n - 1, n - 1, -1)))
        return np.array(V), F
    if kind == "MeioDisco":
        seg = 16
        pts = [(0.5 * math.cos(math.pi + math.pi * i / seg), 0.5 * math.sin(math.pi + math.pi * i / seg)) for i in range(seg + 1)]
        V = [(x, y, 0.5) for x, y in pts] + [(x, y, -0.5) for x, y in pts]
        n = len(pts)
        F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
        F += [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)]
        F.append((n - 1, 2 * n - 1, n, 0))
        return np.array(V), F
    return np.array([(.5, -.5, 0), (-.5, -.5, 0), (-.5, .5, 0), (.5, .5, 0)]), [(0, 1, 2, 3)]


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


for cid in ids:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = re.search(r"static GameObject H%d\(\)(.*?)\n        }" % cid, code, re.S)
    body = m.group(1)
    groups = {"raiz": np.eye(4)}
    bmats = {}
    for line in body.splitlines():
        g = re.search(r"var (\w+) = ITMKit\.Grupo\((\w+), \"[^\"]*\", " + ", ".join([NUM] * 6), line)
        if g:
            par = groups.get(g.group(2), np.eye(4))
            v = [float(x) for x in g.groups()[2:]]
            groups[g.group(1)] = par @ trs(v[:3], v[3:6])
            continue
        p = re.search(r"ITMKit\.Parte\((\w+), \"([^\"]*)\", Forma\.(\w+), " + ", ".join([NUM] * 9) + r", \"([^\"]*)\", " + NUM, line)
        if not p:
            continue
        par = groups.get(p.group(1), np.eye(4))
        v = [float(x) for x in p.groups()[3:12]]
        matn, param = p.group(13), float(p.group(14))
        W = par @ trs(v[:3], v[3:6], v[6:9])
        Vl, F = shape(p.group(3), param)
        Vw = (W @ np.c_[Vl, np.ones(len(Vl))].T).T[:, :3]
        Vb = Vw[:, [0, 2, 1]]
        Fb = [tuple(reversed(f)) for f in F]
        me = bpy.data.meshes.new(p.group(2))
        me.from_pydata(Vb.tolist(), [], Fb)
        me.update()
        ob = bpy.data.objects.new(p.group(2), me)
        bpy.context.collection.objects.link(ob)
        if matn not in bmats:
            hexc, liso, metal = mats.get(matn, ("#ff00ff", 0.3, 0.0))
            mt = bpy.data.materials.new("orig_" + matn)
            mt.use_nodes = True
            bs = mt.node_tree.nodes["Principled BSDF"]
            bs.inputs["Base Color"].default_value = (*lin(hexc), 1)
            bs.inputs["Roughness"].default_value = 1.0 - liso * 0.85
            bs.inputs["Metallic"].default_value = metal
            bmats[matn] = mt
        ob.data.materials.append(bmats[matn])
        if p.group(3) not in ("Cubo", "Cone", "MeioDisco", "Cilindro"):
            for poly in me.polygons:
                poly.use_smooth = True
    for o in bpy.context.collection.objects:
        o.select_set(True)
    path = os.path.join(out_dir, f"orig_{cid}.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True)
    print("OK", cid, len(bpy.context.collection.objects), "peças ->", path)
