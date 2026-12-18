"""Kuma feito do zero, peça a peça, com malha em quadrados (para subdivisão e para dobrar bem nos emotes).
Cada peça tem o pivô na sua articulação e está pendurada na hierarquia certa:
  Kuma (raiz) > corpo > cabeca > (orelhas, focinho, nariz, boca, olhos, sobrancelhas, tufo)
                     > casaco > gola, mangas, faixa (> no, pontas)
                     > calcoes ; braco_* > mao_* ; perna_* > pe_* > dedos
Corre dentro do Blender (bpy). OFFSET_X põe-no ao lado do modelo de referência."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

OFFSET_X = 1.5
COL_NOME = "Kuma_novo"

# ------------------------------------------------------------------ materiais
CORES = {
    "Kuma_Pelo": ("#b65032", 0.55), "Kuma_Kimono": ("#e6e2ee", 0.7), "Kuma_Faixa": ("#1e1a34", 0.5),
    "Kuma_Focinho": ("#f0dccd", 0.6), "Kuma_OrelhaDentro": ("#c0374f", 0.6), "Kuma_Escuro": ("#1e1a34", 0.35),
    "Kuma_Olho": ("#141226", 0.12), "Kuma_Brilho": ("#ffffff", 0.2),
}


def hexlin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def material(nome):
    m = bpy.data.materials.get(nome)
    if m is None:
        m = bpy.data.materials.new(nome)
        m.use_nodes = True
    hx, rough = CORES[nome]
    rgb = hexlin(hx)
    m.diffuse_color = rgb + [1]
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value = rgb + [1]
            n.inputs["Roughness"].default_value = rough
    return m


# ------------------------------------------------------------------ geometria base
def quad_esfera(cortes=4):
    """Cubo subdividido e esferizado: só quadrados, sem pólos (subdivide sem beliscar)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cortes, use_grid_fill=True)
    for v in bm.verts:
        v.co = v.co.normalized()
    return bm


def deformar(bm, f):
    for v in bm.verts:
        v.co = f(v.co.copy())
    return bm


def elipsoide(c, r, cortes=4, extra=None):
    bm = quad_esfera(cortes)

    def f(d):
        if extra:
            d = extra(d)
        return Vector((c[0] + d.x * r[0], c[1] + d.y * r[1], c[2] + d.z * r[2]))
    return deformar(bm, f)


def tubo(aneis, seg=16, fechar_inicio=False, fechar_fim=False, saltar=None, ciclico=False):
    """aneis: lista de (centro, rx, ry). Faz anéis perpendiculares ao caminho; quads entre anéis.
    saltar(i, j, ponto) -> True deixa a face de fora (aberturas como o decote)."""
    bm = bmesh.new()
    cs = [Vector(a[0]) for a in aneis]
    rings = []
    for i, (c, rx, ry) in enumerate(aneis):
        c = Vector(c)
        if ciclico:
            t = (cs[(i + 1) % len(cs)] - cs[i - 1])
        else:
            t = cs[min(i + 1, len(cs) - 1)] - cs[max(i - 1, 0)]
        t.normalize()
        ref = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0))
        u = (ref - t * ref.dot(t)).normalized()
        w = t.cross(u)
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            p = c + u * (rx * math.cos(a)) + w * (ry * math.sin(a))
            ring.append(bm.verts.new(p))
        rings.append(ring)
    n = len(rings)
    for i in range(n if ciclico else n - 1):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for j in range(seg):
            q = [r0[j], r0[(j + 1) % seg], r1[(j + 1) % seg], r1[j]]
            if saltar and saltar(i, j, sum((v.co for v in q), Vector()) / 4):
                continue
            bm.faces.new(q)
    if fechar_inicio:
        bm.faces.new(list(reversed(rings[0])))
    if fechar_fim:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def caixa_redonda(c, meio, rot=(0, 0, 0)):
    """Cubo com um corte por aresta: com a subdivisão fica uma caixa de cantos redondos."""
    from mathutils import Euler
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    m = Matrix.Translation(Vector(c)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*meio, 1))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts[:])
    return bm


def juntar(*bms):
    out = bmesh.new()
    for b in bms:
        me = bpy.data.meshes.new("_tmp")
        b.to_mesh(me)
        out.from_mesh(me)
        bpy.data.meshes.remove(me)
    return out


# ------------------------------------------------------------------ objetos
COL = None
OBJ = {}


def objeto(nome, bm, pivo, pai, mat, subdiv=2, espessura=0.0, liso=True, crease=False):
    pivo = Vector(pivo)
    bmesh.ops.translate(bm, vec=-pivo, verts=bm.verts[:])
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = liso
    me.materials.append(material(mat))
    ob = bpy.data.objects.new(nome, me)
    COL.objects.link(ob)
    if pai:
        ob.parent = OBJ[pai]
        ob.location = pivo - Vector(OBJ[pai]["pivo_mundo"])
    else:
        ob.location = pivo
    ob["pivo_mundo"] = pivo
    if espessura:
        s = ob.modifiers.new("Espessura", "SOLIDIFY")
        s.thickness = espessura
        s.offset = -1
        s.use_even_offset = True
    if subdiv:
        m = ob.modifiers.new("Suavizar", "SUBSURF")
        m.levels = subdiv
        m.render_levels = subdiv
    OBJ[nome] = ob
    return ob


def espelhos(nome_base, construir, pai_base=None, **kw):
    """Cria a peça esquerda (+x) e a direita (-x) a partir da mesma construção."""
    for lado, s in (("esq", 1), ("dir", -1)):
        bm, pivo = construir(s)
        pai = pai_base.format(lado=lado) if pai_base else None
        objeto(f"{nome_base}_{lado}", bm, pivo, pai, **kw)


# ------------------------------------------------------------------ medidas (do modelo de referência)
CAB_C = Vector((0, 0.06, 0.555))
CORPO_Y = 0.03


def casaco_perfil(z):
    """meia-largura x, meia-profundidade y do casaco em altura z"""
    pts = [(-0.64, 0.37, 0.30), (-0.58, 0.385, 0.31), (-0.5, 0.33, 0.29), (-0.42, 0.30, 0.28), (-0.3, 0.29, 0.275),
           (-0.15, 0.29, 0.27), (0.0, 0.285, 0.255), (0.1, 0.26, 0.24), (0.17, 0.235, 0.22)]
    for (z0, x0, y0), (z1, x1, y1) in zip(pts, pts[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    return pts[-1][1], pts[-1][2]


def construir():
    global COL
    COL = bpy.data.collections.get(COL_NOME)
    if COL:
        for o in list(COL.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        COL = bpy.data.collections.new(COL_NOME)
        bpy.context.scene.collection.children.link(COL)
    OBJ.clear()

    raiz = bpy.data.objects.new("Kuma", None)
    raiz.empty_display_type = "ARROWS"
    raiz.empty_display_size = 0.3
    COL.objects.link(raiz)
    raiz.location = (OFFSET_X, 0, -1.0)            # a raiz fica no chão, entre os pés
    raiz["pivo_mundo"] = Vector((0, 0, -1.0))
    OBJ["Kuma"] = raiz

    # ---------------- corpo (pelo por baixo da roupa: aparece no decote e no pescoço)
    aneis = []
    for z in [-0.55, -0.4, -0.2, 0.0, 0.12, 0.2, 0.26]:
        x, y = casaco_perfil(min(z, 0.17))
        k = 0.93 if z < 0.17 else 0.85
        aneis.append(((0, CORPO_Y, z), x * k, y * k))
    objeto("corpo", tubo(aneis, 16, True, True), (0, CORPO_Y, -0.55), "Kuma", "Kuma_Pelo")

    # ---------------- cabeça: elipsoide com bochechas mais largas em baixo e testa ligeiramente achatada
    def cab(d):
        n = 2.35                                  # superelipsoide: entre esfera (2) e cubo (∞)
        k = (abs(d.x) ** n + abs(d.y) ** 2.2 + abs(d.z) ** n) ** (1 / n)
        d = d / k
        bochecha = 1 + 0.07 * math.exp(-((d.z + 0.45) / 0.35) ** 2)
        zz = d.z * (0.88 if d.z < 0 else 1.0)
        return Vector((d.x * bochecha, d.y * (0.95 if d.y < 0 else 1.0), zz))
    objeto("cabeca", elipsoide(CAB_C, (0.5, 0.41, 0.4), 5, cab), (0, 0.03, 0.2), "corpo", "Kuma_Pelo")

    # tufo no topo (3 picos curvos)
    tufo = []
    for k, (dx, inc) in enumerate([(-0.04, -0.35), (0.0, 0.0), (0.04, 0.35)]):
        base = Vector((dx, 0.02, 0.93))
        aneis = []
        for i in range(5):
            t = i / 4
            p = base + Vector((math.sin(inc) * 0.07 * t, 0.03 * t * t, 0.09 * t))
            r = 0.035 * (1 - t) + 0.004
            aneis.append((p, r, r))
        tufo.append(tubo(aneis, 8, False, True))
    objeto("tufo", juntar(*tufo), (0, 0.02, 0.93), "cabeca", "Kuma_Pelo", subdiv=1)

    # orelhas (pelo) e interior (rosa)
    def orelha(s):
        c = Vector((0.43 * s, 0.03, 0.83))
        rot = Matrix.Rotation(-0.38 * s, 4, "Y")

        def f(d):
            d = Vector((d.x * 0.165, d.y * 0.075, d.z * 0.158))
            return c + (rot @ d.to_4d()).to_3d()
        return deformar(quad_esfera(3), f), c
    espelhos("orelha", orelha, "cabeca", mat="Kuma_Pelo")

    def orelha_dentro(s):
        c = Vector((0.44 * s, -0.03, 0.84))
        rot = Matrix.Rotation(-0.38 * s, 4, "Y")

        def f(d):
            d = Vector((d.x * 0.105, d.y * 0.025, d.z * 0.1))
            return c + (rot @ d.to_4d()).to_3d()
        return deformar(quad_esfera(3), f), c
    espelhos("orelha_dentro", orelha_dentro, "orelha_{lado}", mat="Kuma_OrelhaDentro")

    # focinho, nariz (triângulo arredondado), boca
    objeto("focinho", elipsoide((0, -0.305, 0.285), (0.19, 0.115, 0.14), 4), (0, -0.305, 0.285), "cabeca",
           "Kuma_Focinho")

    def nariz(d):
        return Vector((d.x * (1 + 0.35 * d.z), d.y, d.z * 0.85 - 0.1 * (1 - abs(d.x)) * max(-d.z, 0)))
    objeto("nariz", elipsoide((0, -0.415, 0.372), (0.085, 0.045, 0.06), 3, nariz), (0, -0.415, 0.372), "focinho",
           "Kuma_Escuro")
    boca = []
    linha = [(0, -0.43, 0.33), (0, -0.432, 0.29), (0, -0.43, 0.265)]
    boca.append(tubo([(p, 0.008, 0.008) for p in linha], 6, True, True))
    for s in (1, -1):
        arco = [(0, -0.43, 0.265), (0.035 * s, -0.428, 0.252), (0.07 * s, -0.42, 0.262), (0.09 * s, -0.412, 0.28)]
        boca.append(tubo([(p, 0.008, 0.008) for p in arco], 6, True, True))
    objeto("boca", juntar(*boca), (0, -0.43, 0.29), "focinho", "Kuma_Escuro", subdiv=1)

    # olhos com brilho
    def olho(s):
        c = Vector((0.19 * s, -0.285, 0.475))
        return elipsoide(c, (0.072, 0.045, 0.078), 3), c
    espelhos("olho", olho, "cabeca", mat="Kuma_Olho")

    def brilho(s):
        c = Vector((0.165 * s, -0.33, 0.5))
        return elipsoide(c, (0.018, 0.008, 0.02), 2), c
    espelhos("brilho_olho", brilho, "olho_{lado}", mat="Kuma_Brilho", subdiv=1)

    # sobrancelhas zangadas: caixas arredondadas, a ponta de dentro mais baixa, a seguir a curva da testa
    def sobrancelha(s):
        c = Vector((0.185 * s, -0.315, 0.585))
        bm = caixa_redonda(c, (0.13, 0.045, 0.05), (0, -0.42 * s, 0.32 * s))
        return bm, c
    espelhos("sobrancelha", sobrancelha, "cabeca", mat="Kuma_Escuro", subdiv=2)

    # ---------------- casaco com decote em V (até à faixa) e saia que abre em baixo
    zs = [-0.64, -0.6, -0.54, -0.46, -0.38, -0.3, -0.22, -0.12, -0.02, 0.06, 0.12, 0.17]
    aneis = []
    for z in zs:
        x, y = casaco_perfil(z)
        aneis.append(((0, CORPO_Y, z), x, y))
    SEG = 40

    def decote(i, j, p):
        z = p.z
        if z < -0.24 or p.y > CORPO_Y:
            return False
        meia = 0.02 + (z + 0.24) / (0.17 + 0.24) * 0.16          # meia-largura do V à altura z
        return abs(p.x) < meia
    objeto("casaco", tubo(aneis, SEG, saltar=decote), (0, CORPO_Y, 0.1), "corpo", "Kuma_Kimono", espessura=0.018)

    # gola: tira que sobe pela borda do V, dá a volta ao pescoço e desce do outro lado
    caminho = []
    for k in range(7):                                   # lado esquerdo, de baixo para cima
        t = k / 6
        z = -0.24 + t * (0.17 + 0.24)
        meia = 0.02 + t * 0.16
        x, y = casaco_perfil(z)
        yy = CORPO_Y - y * math.sqrt(max(1 - (meia / x) ** 2, 0.05)) - 0.012
        caminho.append(Vector((meia + 0.025, yy, z)))
    x0, y0 = casaco_perfil(0.17)
    a0 = math.atan2((caminho[-1].y - CORPO_Y) / y0, caminho[-1].x / x0)     # ângulo do topo do V (à frente)
    pesc = []
    for k in range(1, 12):                               # volta por trás do pescoço até ao outro lado
        a = a0 + k / 12 * (math.pi - 2 * a0)
        pesc.append(Vector((x0 * 0.97 * math.cos(a), CORPO_Y + y0 * 0.97 * math.sin(a), 0.19)))
    lado_dir = [Vector((-p.x, p.y, p.z)) for p in reversed(caminho)]
    pts = caminho + pesc + lado_dir
    bm = bmesh.new()
    largura, esp = 0.085, 0.024
    lin = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        fora = Vector((p.x, p.y - CORPO_Y, 0)).normalized()
        lat = t.cross(fora).normalized()
        q = [p - lat * largura / 2, p + lat * largura / 2, p + lat * largura / 2 + fora * esp,
             p - lat * largura / 2 + fora * esp]
        lin.append([bm.verts.new(v) for v in q])
    for a, b in zip(lin, lin[1:]):
        for j in range(4):
            bm.faces.new([a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]])
    bm.faces.new(list(reversed(lin[0])))
    bm.faces.new(lin[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    objeto("gola", bm, (0, CORPO_Y, 0.17), "casaco", "Kuma_Kimono", subdiv=1)

    # mangas: tubo que abre para baixo, com bainha dobrada
    def manga(s):
        aneis = [((0.17 * s, 0.07, 0.09), 0.085, 0.09), ((0.28 * s, 0.072, 0.04), 0.105, 0.11),
                 ((0.35 * s, 0.07, -0.05), 0.12, 0.122), ((0.395 * s, 0.066, -0.115), 0.13, 0.13),
                 ((0.405 * s, 0.065, -0.135), 0.142, 0.14), ((0.41 * s, 0.065, -0.15), 0.143, 0.141),
                 ((0.408 * s, 0.065, -0.16), 0.133, 0.132)]
        return tubo(aneis, 16), Vector((0.3 * s, 0.075, 0.06))
    espelhos("manga", manga, None, mat="Kuma_Kimono", espessura=0.016)
    for l in ("esq", "dir"):
        OBJ[f"manga_{l}"].parent = OBJ["casaco"]
        OBJ[f"manga_{l}"].location = Vector(OBJ[f"manga_{l}"]["pivo_mundo"]) - Vector(OBJ["casaco"]["pivo_mundo"])

    # faixa (cinto) a toda a volta, nó à frente e duas pontas penduradas
    aneis = []
    for z in [-0.4, -0.38, -0.28, -0.26]:
        x, y = casaco_perfil(z)
        k = 0.035 if -0.39 < z < -0.27 else 0.02
        aneis.append(((0, CORPO_Y, z), x + k, y + k))
    objeto("faixa", tubo(aneis, SEG, True, True), (0, CORPO_Y, -0.33), "casaco", "Kuma_Faixa")
    # (o tubo fechado em cima e em baixo faz um anel sólido; o interior fica escondido pelo corpo)
    objeto("faixa_no", caixa_redonda((0, -0.3, -0.33), (0.07, 0.04, 0.065), (0.0, 0, 0)), (0, -0.3, -0.33), "faixa",
           "Kuma_Faixa")

    def ponta(s):
        pts = [(0.035 * s, -0.31, -0.37), (0.05 * s, -0.33, -0.45), (0.065 * s, -0.335, -0.55),
               (0.08 * s, -0.33, -0.63), (0.09 * s, -0.325, -0.68)]
        return tubo([(p, 0.045, 0.014) for p in pts], 8, True, True), Vector(pts[0])
    espelhos("faixa_ponta", ponta, None, mat="Kuma_Faixa")
    for l in ("esq", "dir"):
        OBJ[f"faixa_ponta_{l}"].parent = OBJ["faixa_no"]
        OBJ[f"faixa_ponta_{l}"].location = Vector(OBJ[f"faixa_ponta_{l}"]["pivo_mundo"]) - Vector(OBJ["faixa_no"]["pivo_mundo"])

    # calções: anca (escondida pelo casaco) + duas pernas largas
    anca = tubo([((0, 0.04, -0.62), 0.33, 0.26), ((0, 0.04, -0.48), 0.31, 0.25)], 16, True, True)
    pernas = []
    for s in (1, -1):
        pernas.append(tubo([((0.17 * s, 0.05, -0.55), 0.16, 0.17), ((0.19 * s, 0.05, -0.7), 0.18, 0.18),
                            ((0.2 * s, 0.05, -0.79), 0.19, 0.185), ((0.2 * s, 0.05, -0.815), 0.185, 0.18)], 16))
    objeto("calcoes", juntar(anca, *pernas), (0, 0.04, -0.55), "corpo", "Kuma_Kimono", espessura=0.016)

    # pernas e patas
    def perna(s):
        return tubo([((0.19 * s, 0.04, -0.6), 0.13, 0.13), ((0.2 * s, 0.03, -0.75), 0.135, 0.135),
                     ((0.23 * s, 0.0, -0.86), 0.16, 0.16)], 12, True, True), Vector((0.19 * s, 0.04, -0.6))
    espelhos("perna", perna, None, mat="Kuma_Pelo")
    for l in ("esq", "dir"):
        OBJ[f"perna_{l}"].parent = OBJ["Kuma"]
        OBJ[f"perna_{l}"].location = Vector(OBJ[f"perna_{l}"]["pivo_mundo"]) - Vector(OBJ["Kuma"]["pivo_mundo"])

    def pe(s):
        def f(d):
            if d.z < 0:
                d = Vector((d.x, d.y, d.z * 0.7))
            return d
        return elipsoide((0.255 * s, -0.02, -0.875), (0.2, 0.255, 0.15), 4, f), Vector((0.25 * s, 0.0, -0.86))
    espelhos("pe", pe, "perna_{lado}", mat="Kuma_Pelo")

    def dedos(s):
        bms = [elipsoide((0.255 * s + dx, -0.195, -0.915), (0.068, 0.085, 0.065), 2) for dx in (-0.1, 0.0, 0.1)]
        return juntar(*bms), Vector((0.255 * s, -0.195, -0.915))
    espelhos("dedos", dedos, "pe_{lado}", mat="Kuma_Pelo", subdiv=1)

    # braços (ombro > cotovelo > pulso) e punhos fechados
    def braco(s):
        aneis = [((0.27 * s, 0.07, 0.04), 0.1, 0.105), ((0.36 * s, 0.065, -0.08), 0.115, 0.115),
                 ((0.43 * s, 0.05, -0.2), 0.125, 0.125), ((0.47 * s, 0.035, -0.31), 0.13, 0.125),
                 ((0.49 * s, 0.02, -0.4), 0.115, 0.11)]
        return tubo(aneis, 12, True, True), Vector((0.27 * s, 0.07, 0.04))
    espelhos("braco", braco, None, mat="Kuma_Pelo")
    for l in ("esq", "dir"):
        OBJ[f"braco_{l}"].parent = OBJ["corpo"]
        OBJ[f"braco_{l}"].location = Vector(OBJ[f"braco_{l}"]["pivo_mundo"]) - Vector(OBJ["corpo"]["pivo_mundo"])

    def mao(s):
        punho = elipsoide((0.5 * s, 0.0, -0.5), (0.135, 0.145, 0.13), 4)
        nos = [elipsoide((0.5 * s + 0.02 * s, -0.13, -0.47 + dz), (0.07, 0.035, 0.032), 2)
               for dz in (0.04, -0.01, -0.06)]
        polegar = elipsoide((0.41 * s, -0.1, -0.47), (0.045, 0.055, 0.06), 2)
        return juntar(punho, polegar, *nos), Vector((0.49 * s, 0.02, -0.41))
    espelhos("mao", mao, "braco_{lado}", mat="Kuma_Pelo")

    for o in COL.objects:
        if "pivo_mundo" in o:
            del o["pivo_mundo"]
    return COL


if __name__ == "__main__":
    construir()
