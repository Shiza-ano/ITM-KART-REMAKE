"""Pilotos v4 — feitos para bater com a ficha de personagens que o Augusto escolheu (build/ficha/alvo.png).
Altura ~1,0 m, Z para cima, frente = +Y, direita do piloto = +X (lado "R").
Cada peça fica presa a um osso (peças rígidas): o esqueleto mexe sem esticar nem rasgar nada."""
from __future__ import annotations

import math

import toy as T
from mathutils import Vector

DARK = "#1e1b24"


def V(*a):
    return Vector(a)


def rig(j: dict, extra=()):
    """Esqueleto humanoide a partir das juntas do lado direito (x>0); o esquerdo é o espelho."""
    b = [("root", (0, 0, 0), (0, 0, 0.08), None),
         ("hips", (0, 0, j["pelvis"]), (0, 0, j["chest"]), "root"),
         ("spine", (0, 0, j["chest"]), (0, 0, j["neck"]), "hips"),
         ("head", (0, 0, j["neck"]), (0, 0, j["top"]), "spine")]
    for s, k in ((1, "R"), (-1, "L")):
        m = lambda p: (p[0] * s, p[1], p[2])
        b += [(f"upper_arm.{k}", m(j["sh"]), m(j["el"]), "spine"),
              (f"forearm.{k}", m(j["el"]), m(j["wr"]), f"upper_arm.{k}"),
              (f"hand.{k}", m(j["wr"]), m(j["hd"]), f"forearm.{k}"),
              (f"thigh.{k}", m(j["hip"]), m(j["kn"]), "hips"),
              (f"shin.{k}", m(j["kn"]), m(j["an"]), f"thigh.{k}"),
              (f"foot.{k}", m(j["an"]), m(j["toe"]), f"shin.{k}")]
    return b + list(extra)


def mx(p, s):
    return (p[0] * s, p[1], p[2])


def eye(m, c, r, yaw, hl=True):
    """Olho preto oval com um brilho branco (como na ficha)."""
    T.ell(m, c, r, rot=(0, 0, yaw))
    if hl:
        w = T.mat("brilho_olho", "#ffffff", 0.3)
        T.ell(w, (c[0] + r[0] * 0.35 * (1 if yaw < 0 else -1) * 0, c[1] + r[1] * 0.9, c[2] + r[2] * 0.35),
              (r[0] * 0.28, r[1] * 0.3, r[2] * 0.26), rot=(0, 0, yaw))


def head(m, secs, exp=2.15):
    """Cabeça numa só peça (sem costuras): secções ao longo de Z (z, raio_x, raio_y)."""
    return T.loft(m, [((0, 0, z), rx, ry, exp) for (z, rx, ry) in secs], steps=48, sub=2, axis="z")


def brow(m, c, size, ang, s, yaw):
    """Sobrancelha grossa: ponta de dentro mais baixa (cara zangada/confiante)."""
    T.rbox(m, c, size, min(size) * 0.45, rot=(0, -s * ang, s * yaw))


# ============================================================================== KUMA
def kuma():
    fur = T.mat("pelo_kuma", "#c4602e", 0.7)
    furd = T.mat("pelo_orelha", "#8a3a1b", 0.7)
    gi = T.mat("kimono", "#f2f2f6", 0.65)
    belt = T.mat("faixa_preta", "#25242c", 0.6)
    muz = T.mat("focinho", "#f3ece6", 0.6)
    dk = T.mat("olhos", DARK, 0.25, coat=0.6)
    br = T.mat("sobrancelhas", "#2b2a33", 0.6)
    j = dict(pelvis=0.17, chest=0.25, neck=0.45, top=0.99, sh=(0.165, 0, 0.415), el=(0.215, 0.0, 0.335),
             wr=(0.235, 0.01, 0.255), hd=(0.24, 0.012, 0.17), hip=(0.088, 0, 0.17), kn=(0.085, 0, 0.115),
             an=(0.085, 0, 0.06), toe=(0.085, 0.11, 0.03))
    with T.on("head"):
        head(fur, [(0.47, 0.08, 0.07), (0.5, 0.17, 0.15), (0.55, 0.24, 0.21), (0.62, 0.28, 0.245),
                   (0.71, 0.292, 0.258), (0.8, 0.276, 0.248), (0.87, 0.24, 0.22), (0.93, 0.18, 0.165),
                   (0.965, 0.11, 0.1), (0.985, 0.03, 0.03)], exp=2.0)
        for s in (1, -1):
            T.ell(fur, (0.218 * s, -0.045, 0.9), (0.09, 0.05, 0.09), rot=(0, 0, -s * 8))
            T.ell(furd, (0.214 * s, -0.008, 0.895), (0.056, 0.022, 0.056), rot=(0, 0, -s * 8))
            eye(dk, (0.088 * s, 0.236, 0.69), (0.052, 0.014, 0.05), yaw=-s * 17, hl=False)
            brow(br, (0.09 * s, 0.243, 0.742), (0.13, 0.04, 0.046), 24, s, -s * 17)
        T.ell(muz, (0, 0.215, 0.6), (0.108, 0.062, 0.074))
        T.ell(dk, (0, 0.272, 0.636), (0.037, 0.026, 0.025))
        T.limb(dk, [(-0.036, 0.27, 0.566), (0, 0.278, 0.58), (0.036, 0.27, 0.566)], [0.0065, 0.0065, 0.0065])
        T.limb(dk, [(0, 0.278, 0.614), (0, 0.28, 0.582)], [0.0055, 0.0055])
    with T.on("spine"):
        T.rbox(gi, (0, 0, 0.325), (0.335, 0.24, 0.27), 0.08, taper=(0.92, 0.95))
        T.rbox(fur, (0, 0.112, 0.43), (0.075, 0.012, 0.075), 0.008, rot=(0, 45, 0))
        for s in (1, -1):
            T.rbox(gi, (0.04 * s, 0.119, 0.388), (0.05, 0.012, 0.14), 0.005, rot=(0, -s * 33, 0))
        T.rbox(belt, (0, 0, 0.28), (0.362, 0.258, 0.062), 0.028)
        T.rbox(belt, (0, 0.138, 0.28), (0.076, 0.04, 0.062), 0.02)
        for s in (1, -1):
            T.rbox(belt, (0.04 * s, 0.14, 0.2), (0.046, 0.02, 0.135), 0.009, rot=(0, s * 18, 0))
    with T.on("hips"):
        T.rbox(gi, (0, 0, 0.18), (0.25, 0.17, 0.06), 0.028)
    for s, k in ((1, "R"), (-1, "L")):
        with T.on(f"upper_arm.{k}"):
            T.ball(gi, mx(j["sh"], s), 0.078)
            T.cone(gi, mx(j["sh"], s), mx((0.215, 0.0, 0.335), s), 0.076, 0.072)
        with T.on(f"forearm.{k}"):
            T.limb(fur, [mx((0.215, 0.0, 0.345), s), mx(j["wr"], s)], [0.056, 0.06])
        with T.on(f"hand.{k}"):
            T.rbox(fur, mx((0.238, 0.012, 0.215), s), (0.105, 0.115, 0.115), 0.048)
            T.ball(fur, mx((0.205, 0.065, 0.23), s), 0.028)
        with T.on(f"thigh.{k}"):
            T.cyl(gi, mx((0.088, 0, 0.16), s), 0.084, 0.085, bevel=0.02)
        with T.on(f"shin.{k}"):
            T.cyl(fur, mx((0.088, 0, 0.09), s), 0.07, 0.08, bevel=0.01)
        with T.on(f"foot.{k}"):
            T.rbox(fur, mx((0.09, 0.03, 0.042), s), (0.145, 0.215, 0.085), 0.04)
    return rig(j)


def claws(m, base, fwd, n=3, spread=0.035, r=0.016, ln=0.035):
    """Garras brancas (cones) à frente de um pé ou mão."""
    f = Vector(fwd).normalized()
    side = f.cross(Vector((0, 0, 1))).normalized()
    for i in range(n):
        o = (i - (n - 1) / 2) * spread
        b0 = Vector(base) + side * o
        T.cone(m, b0, b0 + f * ln - Vector((0, 0, ln * 0.35)), r, 0.002)


def spike(m, base, d, size):
    """Placa de dorso em losango (pirâmide de 4 lados, achatada)."""
    d = Vector(d).normalized()
    ob = T.cone(m, base, Vector(base) + d * size, size * 0.55, 0.004, verts=4)
    return ob


# ============================================================================== DINO
def dino():
    sk = T.mat("pele_dino", "#1f6fe8", 0.5)
    bel = T.mat("barriga_dino", "#57c6f7", 0.55)
    cap = T.mat("bone_dino", "#ffc72c", 0.55)
    capd = T.mat("bone_furo", "#2a2020", 0.7)
    pink = T.mat("oculos_rosa", "#ff2f9a", 0.35)
    lens = T.mat("lentes", "#1b1626", 0.1, coat=0.8)
    spk = T.mat("espinhos", "#f7c21a", 0.5)
    wht = T.mat("dentes_garras", "#fbfbff", 0.35)
    mouth = T.mat("boca_dino", "#e0307c", 0.5)
    dk = T.mat("narinas", "#173a8a", 0.6)
    j = dict(pelvis=0.2, chest=0.3, neck=0.48, top=0.99, sh=(0.2, 0.03, 0.42), el=(0.245, 0.06, 0.35),
             wr=(0.245, 0.08, 0.29), hd=(0.245, 0.1, 0.24), hip=(0.12, 0, 0.2), kn=(0.125, 0.02, 0.12),
             an=(0.125, 0.0, 0.06), toe=(0.125, 0.13, 0.03))
    extra = [("tail", (0, -0.12, 0.22), (0, -0.55, 0.12), "hips")]
    with T.on("spine"):
        T.loft(sk, [((0, 0, z), rx, ry, 2.0) for (z, rx, ry) in
                    [(0.1, 0.12, 0.11), (0.14, 0.19, 0.17), (0.22, 0.215, 0.185), (0.32, 0.21, 0.18),
                     (0.42, 0.18, 0.16), (0.5, 0.13, 0.12), (0.54, 0.06, 0.06)]], steps=40, sub=2, axis="z")
        T.ell(bel, (0, 0.105, 0.29), (0.135, 0.085, 0.19))
        for (pt, sz) in (((0, -0.14, 0.47), 0.085), ((0, -0.18, 0.37), 0.1), ((0, -0.19, 0.26), 0.095)):
            spike(spk, pt, (0, -1, 0.35), sz)
    with T.on("tail"):
        T.tube(sk, [(0, -0.1, 0.22), (0, -0.3, 0.15), (0, -0.46, 0.11), (0, -0.6, 0.13)], [0.12, 0.085, 0.05, 0.016])
        for (pt, sz) in (((0, -0.3, 0.22), 0.08), ((0, -0.43, 0.15), 0.065), ((0, -0.53, 0.15), 0.05)):
            spike(spk, pt, (0, -0.5, 1), sz)
    with T.on("head"):
        T.ell(sk, (0, 0.0, 0.66), (0.25, 0.225, 0.2))
        T.loft(sk, [((0, y, z), rx, rz, 2.6) for (y, z, rx, rz) in
                    [(-0.02, 0.62, 0.24, 0.13), (0.12, 0.615, 0.258, 0.125), (0.24, 0.61, 0.25, 0.115),
                     (0.32, 0.605, 0.22, 0.1), (0.37, 0.6, 0.15, 0.07), (0.385, 0.598, 0.06, 0.03)]], steps=40, sub=2)
        T.loft(sk, [((0, y, z), rx, rz, 2.6) for (y, z, rx, rz) in
                    [(-0.02, 0.48, 0.2, 0.065), (0.12, 0.47, 0.215, 0.058), (0.22, 0.468, 0.185, 0.046),
                     (0.27, 0.468, 0.13, 0.034), (0.285, 0.468, 0.04, 0.014)]], steps=40, sub=2)
        T.ell(mouth, (0, 0.17, 0.5), (0.222, 0.17, 0.035))
        for x in (-0.18, -0.11, 0.11, 0.18):
            y = 0.385 * (1 - (x / 0.265) ** 2) ** 0.5 - 0.025
            T.cone(wht, (x, y, 0.5), (x, y + 0.004, 0.45), 0.02, 0.002)
        for s in (1, -1):
            T.ell(dk, (0.05 * s, 0.37, 0.65), (0.016, 0.01, 0.011))
        # óculos de sol rosa quadrados (grandes, à frente dos olhos)
        for s in (1, -1):
            T.rbox(pink, (0.12 * s, 0.25, 0.7), (0.215, 0.05, 0.14), 0.02)
            T.rbox(lens, (0.12 * s, 0.277, 0.7), (0.168, 0.01, 0.096), 0.008)
            T.rbox(pink, (0.235 * s, 0.09, 0.725), (0.026, 0.3, 0.026), 0.01)
        T.rbox(pink, (0, 0.25, 0.725), (0.07, 0.045, 0.035), 0.01)
        # boné amarelo de lado
        crown = T.ell(cap, (0, -0.02, 0.785), (0.235, 0.228, 0.205))
        T.cut(crown, (0, 0, 0.785), (0, 0, 1))
        T.rbox(cap, (0, -0.02, 0.79), (0.46, 0.445, 0.03), 0.014)
        bd = Vector((0.7, 0.72, 0)).normalized()
        T.rbox(cap, Vector((0, -0.02, 0.79)) + bd * 0.29, (0.27, 0.24, 0.026), 0.012,
               rot=(8, 0, -math.degrees(math.atan2(bd.x, bd.y))))
        T.ball(cap, (0, -0.02, 0.988), 0.024)
        T.ell(capd, (-0.15, -0.16, 0.82), (0.05, 0.02, 0.034), rot=(0, 0, 40))
    for s, k in ((1, "R"), (-1, "L")):
        with T.on(f"upper_arm.{k}"):
            T.limb(sk, [mx(j["sh"], s), mx(j["el"], s)], [0.078, 0.07])
        with T.on(f"forearm.{k}"):
            T.limb(sk, [mx(j["el"], s), mx(j["wr"], s)], [0.068, 0.064])
        with T.on(f"hand.{k}"):
            T.rbox(sk, mx((0.25, 0.09, 0.265), s), (0.09, 0.1, 0.085), 0.038)
            claws(wht, mx((0.25, 0.13, 0.23), s), (0, 0.6, -1), n=3, spread=0.028, r=0.011, ln=0.028)
        with T.on(f"thigh.{k}"):
            T.ell(sk, mx((0.12, 0.01, 0.15), s), (0.105, 0.115, 0.115))
        with T.on(f"foot.{k}"):
            T.rbox(sk, mx((0.125, 0.04, 0.04), s), (0.16, 0.22, 0.08), 0.038)
            claws(wht, mx((0.125, 0.15, 0.03), s), (0, 1, 0), n=3, spread=0.045, r=0.016, ln=0.035)
    return rig(j, extra)


# ============================================================================== GAVIÃO
def gaviao():
    wht = T.mat("penas_brancas", "#f4f2f2", 0.6)
    capm = T.mat("gorro_aviador", "#7a3f22", 0.5)
    capd = T.mat("gorro_banda", "#3e2418", 0.55)
    gold = T.mat("oculos_latao", "#e8b020", 0.3, metal=0.8)
    glass = T.mat("lente_amarela", "#ffd34a", 0.1, coat=1.0)
    beak = T.mat("bico", "#ffd21f", 0.45)
    beakt = T.mat("bico_ponta", "#4a4b55", 0.45)
    dk = T.mat("olhos", DARK, 0.25, coat=0.6)
    jac = T.mat("casaco_leather", "#6e2f22", 0.55)
    jacd = T.mat("casaco_escuro", "#55231a", 0.6)
    shirt = T.mat("camisa", "#f2efe9", 0.6)
    strap = T.mat("alcas", "#d8b083", 0.6)
    beltm = T.mat("cinto", "#4c3b35", 0.6)
    silver = T.mat("fivela", "#c9cdd6", 0.3, metal=0.9)
    pants = T.mat("calcoes", "#5b4c58", 0.65)
    wing = T.mat("asas", "#5a2f1f", 0.6)
    wingl = T.mat("asas_claras", "#8a5338", 0.6)
    hand = T.mat("maos", "#a8653f", 0.6)
    leg = T.mat("patas", "#ffcc1c", 0.45)
    claw = T.mat("garras", "#2b2a33", 0.35)
    j = dict(pelvis=0.2, chest=0.28, neck=0.52, top=1.0, sh=(0.18, 0, 0.46), el=(0.225, 0.0, 0.36),
             wr=(0.235, 0.01, 0.27), hd=(0.235, 0.015, 0.2), hip=(0.075, 0, 0.18), kn=(0.08, 0, 0.11),
             an=(0.08, 0.0, 0.05), toe=(0.08, 0.1, 0.02))
    extra = [("wing.R", (0.17, -0.06, 0.48), (0.36, -0.07, 0.17), "spine"),
             ("wing.L", (-0.17, -0.06, 0.48), (-0.36, -0.07, 0.17), "spine")]
    with T.on("head"):
        head(wht, [(0.53, 0.1, 0.09), (0.56, 0.2, 0.18), (0.62, 0.245, 0.22), (0.7, 0.255, 0.235),
                   (0.79, 0.245, 0.23), (0.86, 0.21, 0.2), (0.92, 0.15, 0.145), (0.955, 0.06, 0.06)], exp=2.0)
        T.loft(capm, [((0, 0, z), rx, ry, 2.0) for (z, rx, ry) in
                      [(0.8, 0.254, 0.238), (0.84, 0.25, 0.236), (0.9, 0.215, 0.205), (0.95, 0.16, 0.155),
                       (0.985, 0.09, 0.09), (1.0, 0.02, 0.02)]], steps=48, sub=2, axis="z")
        cp = T.loft(capm, [((0, 0, z), rx, ry, 2.0) for (z, rx, ry) in
                           [(0.56, 0.2, 0.185), (0.6, 0.245, 0.225), (0.65, 0.266, 0.246), (0.72, 0.272, 0.252),
                            (0.81, 0.266, 0.25), (0.88, 0.235, 0.222)]], steps=48, sub=2, axis="z")
        T.cut(cp, (0, 0.03, 0.7), (0, -1, 0))
        T.loft(capd, [((0, 0, z), rx, ry, 2.0) for (z, rx, ry) in [(0.795, 0.27, 0.256), (0.85, 0.262, 0.248)]],
               steps=48, sub=1, axis="z")
        for s in (1, -1):
            T.ell(capd, (0.255 * s, -0.02, 0.68), (0.03, 0.07, 0.085))
            gc = Vector((0.105 * s, 0.13, 0.93))
            d = Vector((0, 0.75, 0.66)).normalized()
            T.torus(gold, gc, 0.065, 0.018, rot=T.basis(d))
            T.cyl(glass, gc, 0.058, 0.02, rot=T.basis(d), bevel=0.004)
            eye(dk, (0.12 * s, 0.2, 0.705), (0.05, 0.016, 0.062), yaw=-s * 28, hl=False)
            brow(dk, (0.125 * s, 0.2, 0.772), (0.14, 0.035, 0.04), 20, s, -s * 28)
        T.rbox(gold, (0, 0.17, 0.935), (0.06, 0.02, 0.02), 0.008)
        T.loft(beak, [((0, y, z), rx, rz, 2.2) for (y, z, rx, rz) in
                      [(0.12, 0.72, 0.1, 0.1), (0.2, 0.7, 0.095, 0.09), (0.28, 0.66, 0.072, 0.072),
                       (0.33, 0.61, 0.05, 0.055)]], steps=32, sub=1)
        T.cone(beakt, (0, 0.33, 0.62), (0, 0.345, 0.53), 0.05, 0.004)
    with T.on("spine"):
        T.rbox(shirt, (0, 0.02, 0.38), (0.2, 0.2, 0.26), 0.06)
        for s in (1, -1):
            T.rbox(strap, (0, 0.122, 0.4), (0.16, 0.012, 0.018), 0.006, rot=(0, s * 35, 0))
            T.rbox(jac, (0.115 * s, 0, 0.37), (0.15, 0.25, 0.29), 0.06)
            T.rbox(jacd, (0.07 * s, 0.13, 0.47), (0.08, 0.015, 0.09), 0.01, rot=(0, -s * 20, 0))
        T.rbox(jac, (0, -0.06, 0.37), (0.36, 0.13, 0.29), 0.06)
        T.rbox(beltm, (0, 0, 0.255), (0.33, 0.25, 0.045), 0.02)
        T.rbox(silver, (0, 0.128, 0.255), (0.07, 0.012, 0.05), 0.008)
        T.rbox(beltm, (0, 0.133, 0.255), (0.04, 0.01, 0.024), 0.004)
    with T.on("hips"):
        T.rbox(pants, (0, 0, 0.2), (0.3, 0.22, 0.07), 0.03)
    for s, k in ((1, "R"), (-1, "L")):
        with T.on(f"wing.{k}"):
            for i, (ang, ln, w_) in enumerate(((18, 0.36, 0.14), (30, 0.39, 0.13), (42, 0.37, 0.12), (54, 0.31, 0.11))):
                a = math.radians(ang)
                d = Vector((math.sin(a) * s, -0.15, -math.cos(a))).normalized()
                c = Vector((0.18 * s, -0.07 - i * 0.012, 0.46)) + d * ln * 0.5
                T.ell(wing if i % 2 == 0 else wingl, c, (w_ * 0.5, 0.025, ln * 0.5), rot=T.basis(d, (0, 1, 0)))
                T.ell(wht, Vector((0.18 * s, -0.07 - i * 0.012, 0.46)) + d * ln * 0.95, (w_ * 0.3, 0.02, 0.03),
                      rot=T.basis(d, (0, 1, 0)))
        with T.on(f"upper_arm.{k}"):
            T.ball(jac, mx(j["sh"], s), 0.075)
            T.cone(jac, mx(j["sh"], s), mx(j["el"], s), 0.072, 0.066)
        with T.on(f"forearm.{k}"):
            T.cone(jac, mx(j["el"], s), mx((0.232, 0.008, 0.29), s), 0.068, 0.064)
            T.cyl(jacd, mx((0.232, 0.008, 0.29), s), 0.066, 0.025, bevel=0.008)
        with T.on(f"hand.{k}"):
            T.rbox(hand, mx((0.238, 0.015, 0.235), s), (0.09, 0.1, 0.1), 0.04)
            T.ball(hand, mx((0.21, 0.065, 0.25), s), 0.024)
        with T.on(f"thigh.{k}"):
            T.cyl(pants, mx((0.08, 0, 0.16), s), 0.08, 0.09, bevel=0.02)
        with T.on(f"shin.{k}"):
            T.cyl(leg, mx((0.08, 0, 0.085), s), 0.04, 0.09, bevel=0.01)
        with T.on(f"foot.{k}"):
            T.rbox(leg, mx((0.08, 0.025, 0.03), s), (0.1, 0.12, 0.055), 0.025)
            for t in (-1, 0, 1):
                a = math.radians(t * 32)
                d = Vector((math.sin(a) * 1, math.cos(a), 0))
                b0 = Vector(mx((0.08, 0.04, 0.025), s))
                T.limb(leg, [b0, b0 + d * 0.07], [0.022, 0.018])
                T.cone(claw, b0 + d * 0.08, b0 + d * 0.115 - Vector((0, 0, 0.02)), 0.015, 0.002)
            T.cone(claw, mx((0.08, -0.04, 0.025), s), mx((0.08, -0.08, 0.005), s), 0.014, 0.002)
    return rig(j, extra)


# ============================================================================== COXINHA
def coxinha():
    crust = T.mat("massa_coxinha", "#f5a32c", 0.6)
    crumb = T.mat("migalhas", "#f0951f", 0.7)
    dk = T.mat("olhos", DARK, 0.25, coat=0.6)
    mouth = T.mat("boca", "#7a1a26", 0.5)
    tongue = T.mat("lingua", "#ff4f8a", 0.5)
    teeth = T.mat("dentes", "#ffffff", 0.4)
    blush = T.mat("bochechas", "#ff8a5c", 0.6)
    skirt = T.mat("guardanapo_fabric", "#f7f7fb", 0.7)
    glove = T.mat("luvas", "#fbfbff", 0.5)
    arm = T.mat("bracos", "#e9a052", 0.6)
    shoe = T.mat("sapatos", "#22b35a", 0.45)
    sole = T.mat("solas", "#1b8a46", 0.5)
    j = dict(pelvis=0.17, chest=0.3, neck=0.6, top=0.95, sh=(0.215, 0, 0.4), el=(0.255, 0.01, 0.33),
             wr=(0.295, 0.02, 0.27), hd=(0.305, 0.02, 0.21), hip=(0.09, 0, 0.17), kn=(0.09, 0, 0.13),
             an=(0.09, 0.0, 0.09), toe=(0.095, 0.11, 0.03))
    with T.on("spine"):
        prof = [(0.15, 0.17), (0.2, 0.2), (0.232, 0.28), (0.245, 0.38), (0.242, 0.45), (0.225, 0.55),
                (0.188, 0.65), (0.138, 0.75), (0.092, 0.83), (0.05, 0.9), (0.016, 0.94)]
        T.loft(crust, [((0, 0, z), r, r * 0.95, 2.2) for (r, z) in prof] + [((0, 0, 0.948), 0.003, 0.003, 2.0)],
               steps=48, sub=2, axis="z")
        T.loft(crust, [((0, 0, z), r, r * 0.95, 2.4) for (r, z) in
                       [(0.205, 0.18), (0.24, 0.22), (0.252, 0.3), (0.25, 0.375), (0.24, 0.392)]], steps=48, sub=1, axis="z")
        import random
        rnd = random.Random(3)
        def rad(z):
            for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
                if z0 <= z <= z1:
                    return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
            return 0.01
        for (z, a, rr) in ((0.86, 2.2, 0.03), (0.8, 2.5, 0.032), (0.76, 2.0, 0.028), (0.72, 2.6, 0.026),
                           (0.62, 0.35, 0.034), (0.57, 0.15, 0.03), (0.84, 1.2, 0.024), (0.5, 3.3, 0.026),
                           (0.7, -0.6, 0.024), (0.65, 3.6, 0.028), (0.88, 4.5, 0.022)):
            r = rad(z) * 0.97
            T.ball(crumb, (math.cos(a) * r, math.sin(a) * r * 0.95, z), rr, segs=16)
        for s in (1, -1):
            T.ell(dk, (0.088 * s, 0.226, 0.43), (0.042, 0.016, 0.07), rot=(0, 0, -s * 20))
            T.ell(teeth, (0.088 * s - 0.016, 0.24, 0.46), (0.01, 0.005, 0.013), rot=(0, 0, -s * 20))
            T.ell(blush, (0.16 * s, 0.2, 0.35), (0.04, 0.012, 0.024), rot=(0, 0, -s * 36))
        T.limb(dk, [(-0.06, 0.222, 0.515), (-0.088, 0.226, 0.53), (-0.116, 0.22, 0.517)], [0.009, 0.009, 0.009])
        mo = T.ell(mouth, (0, 0.24, 0.335), (0.068, 0.025, 0.058))
        T.cut(mo, (0, 0, 0.345), (0, 0, -1))
        T.ell(teeth, (0, 0.254, 0.338), (0.052, 0.012, 0.011))
        T.ell(tongue, (0, 0.256, 0.302), (0.036, 0.012, 0.019))
        # guardanapo com folhos
        rings = []
        import bmesh, bpy
        bm = bmesh.new()
        n = 72
        for (r0, z0, amp) in ((0.235, 0.265, 0.0), (0.25, 0.22, 0.008), (0.27, 0.175, 0.018)):
            ring = []
            for i in range(n):
                a = 2 * math.pi * i / n
                w = math.sin(a * 10)
                rr = r0 + 0.012 * w * (amp > 0)
                ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a) * 0.92, z0 + amp * w)))
            rings.append(ring)
        for k in range(len(rings) - 1):
            for i in range(n):
                bm.faces.new((rings[k][i], rings[k][(i + 1) % n], rings[k + 1][(i + 1) % n], rings[k + 1][i]))
        me = bpy.data.meshes.new("saia")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("saia", me)
        bpy.context.collection.objects.link(ob)
        sol = ob.modifiers.new("s", "SOLIDIFY")
        sol.thickness = 0.012
        sd = ob.modifiers.new("sd", "SUBSURF")
        sd.levels = 1
        T._apply_mods(ob)
        T._finish(ob, skirt)
    for s, k in ((1, "R"), (-1, "L")):
        with T.on(f"upper_arm.{k}"):
            T.limb(arm, [mx((0.2, 0, 0.41), s), mx(j["el"], s)], [0.045, 0.04])
        with T.on(f"forearm.{k}"):
            T.limb(arm, [mx(j["el"], s), mx(j["wr"], s)], [0.042, 0.038])
        with T.on(f"hand.{k}"):
            T.cyl(glove, mx((0.29, 0.02, 0.275), s), 0.05, 0.035, bevel=0.012)
            T.rbox(glove, mx((0.305, 0.025, 0.23), s), (0.095, 0.095, 0.09), 0.04)
            T.ball(glove, mx((0.27, 0.07, 0.245), s), 0.026)
        with T.on(f"shin.{k}"):
            T.cyl(arm, mx((0.09, 0, 0.13), s), 0.045, 0.07, bevel=0.008)
        with T.on(f"foot.{k}"):
            T.rbox(shoe, mx((0.095, 0.03, 0.058), s), (0.16, 0.21, 0.1), 0.045)
            T.rbox(sole, mx((0.095, 0.03, 0.012), s), (0.162, 0.215, 0.024), 0.01)
    return rig(j)


# ============================================================================== CRIA
def cria():
    skin = T.mat("pele_cria", "#a35f38", 0.55)
    hair = T.mat("cabelo_platinado", "#d9dade", 0.7)
    capm = T.mat("bone_preto", "#24252e", 0.55)
    red = T.mat("botao_vermelho", "#e0262f", 0.45)
    wht = T.mat("olho_branco", "#ffffff", 0.35)
    dk = T.mat("olhos", DARK, 0.25, coat=0.5)
    shirt = T.mat("camisola_vermelha_fabric", "#e2252f", 0.65)
    stripe = T.mat("riscas_pretas_fabric", "#1d1e26", 0.65)
    gold = T.mat("fio_ouro", "#f2b81e", 0.25, metal=0.9)
    shorts = T.mat("calcoes_pretos_fabric", "#20212b", 0.65)
    sneaker = T.mat("tenis_brancos", "#f5f5f8", 0.5)
    sred = T.mat("tenis_vermelho", "#e0262f", 0.5)
    lip = T.mat("boca", "#5a2a20", 0.5)
    j = dict(pelvis=0.19, chest=0.26, neck=0.47, top=1.0, sh=(0.16, 0, 0.44), el=(0.195, 0.0, 0.34),
             wr=(0.205, 0.01, 0.26), hd=(0.205, 0.015, 0.2), hip=(0.075, 0, 0.19), kn=(0.078, 0, 0.13),
             an=(0.078, 0.0, 0.065), toe=(0.078, 0.11, 0.03))
    with T.on("head"):
        head(skin, [(0.47, 0.1, 0.09), (0.5, 0.21, 0.18), (0.55, 0.262, 0.222), (0.63, 0.278, 0.236),
                    (0.72, 0.278, 0.238), (0.8, 0.262, 0.226), (0.87, 0.22, 0.195), (0.91, 0.15, 0.13), (0.935, 0.04, 0.04)],
             exp=2.6)
        hb = T.loft(hair, [((0, -0.01, z), rx, ry, 2.4) for (z, rx, ry) in
                          [(0.68, 0.262, 0.238), (0.75, 0.265, 0.242), (0.82, 0.25, 0.23)]], steps=48, sub=1, axis="z")
        T.cut(hb, (0, 0.05, 0.75), (0, -1, -0.15))
        cp = T.loft(capm, [((0, -0.005, z), rx, ry, 2.2) for (z, rx, ry) in
                           [(0.73, 0.268, 0.247), (0.82, 0.262, 0.243), (0.9, 0.23, 0.215), (0.96, 0.17, 0.16),
                            (0.99, 0.09, 0.09), (1.0, 0.02, 0.02)]], steps=48, sub=2, axis="z")
        T.ball(red, (0, -0.005, 1.0), 0.022)
        bd = Vector((-0.92, -0.38, 0)).normalized()
        T.rbox(capm, Vector((0, -0.005, 0.72)) + bd * 0.33, (0.28, 0.25, 0.026), 0.012,
               rot=(-22, 0, -math.degrees(math.atan2(bd.x, bd.y))))
        T.ell(capm, (0.0, 0.2, 0.8), (0.04, 0.02, 0.03))
        for s in (1, -1):
            T.ell(skin, (0.255 * s, -0.01, 0.67), (0.03, 0.045, 0.055))
            T.ell(wht, (0.09 * s, 0.226, 0.66), (0.056, 0.012, 0.05), rot=(0, 0, -s * 20))
            T.ell(dk, (0.074 * s, 0.236, 0.655), (0.028, 0.008, 0.042), rot=(0, 0, -s * 20))
            brow(dk, (0.095 * s, 0.226, 0.73), (0.12, 0.03, 0.032), 16, s, -s * 20)
        T.ell(skin, (0, 0.245, 0.6), (0.022, 0.018, 0.018))
        T.limb(lip, [(-0.03, 0.238, 0.548), (0, 0.243, 0.553), (0.03, 0.238, 0.548)], [0.006, 0.006, 0.006])
    with T.on("spine"):
        T.cyl(skin, (0, 0, 0.465), 0.06, 0.04, bevel=0.01)
        body = (0, 0, 0.345)
        size = (0.33, 0.22, 0.26)
        T.rbox(shirt, body, size, 0.075, taper=(0.95, 0.95))
        for zz in (0.25, 0.305, 0.36, 0.415):
            o = T.rbox(stripe, body, (size[0] * 1.012, size[1] * 1.012, size[2] * 1.004), 0.076, taper=(0.95, 0.95))
            T.cut(o, (0, 0, zz - 0.016), (0, 0, 1))
            T.cut(o, (0, 0, zz + 0.016), (0, 0, 1), keep_above=False)
        pts = [(-0.075, 0.02, 0.475), (-0.07, 0.085, 0.445), (-0.035, 0.118, 0.415), (0, 0.124, 0.405),
               (0.035, 0.118, 0.415), (0.07, 0.085, 0.445), (0.075, 0.02, 0.475)]
        T.tube(gold, pts, [0.012] * len(pts))
    with T.on("hips"):
        T.rbox(shorts, (0, 0, 0.2), (0.31, 0.2, 0.07), 0.03)
    for s, k in ((1, "R"), (-1, "L")):
        with T.on(f"upper_arm.{k}"):
            T.ball(shirt, mx(j["sh"], s), 0.06)
            T.cone(shirt, mx(j["sh"], s), mx((0.19, 0, 0.37), s), 0.06, 0.058)
            for zz in (0.42, 0.385):
                T.torus(stripe, mx((0.16 + (0.44 - zz) * 0.6, 0, zz), s), 0.057, 0.007, rot=(0, s * 14, 0))
        with T.on(f"forearm.{k}"):
            T.limb(skin, [mx((0.193, 0, 0.37), s), mx(j["wr"], s)], [0.045, 0.048])
            if s == 1:
                T.torus(gold, mx((0.205, 0.01, 0.275), s), 0.05, 0.01)
        with T.on(f"hand.{k}"):
            T.rbox(skin, mx((0.21, 0.015, 0.225), s), (0.085, 0.09, 0.095), 0.04)
            T.ball(skin, mx((0.185, 0.058, 0.24), s), 0.022)
        with T.on(f"thigh.{k}"):
            T.cyl(shorts, mx((0.08, 0, 0.165), s), 0.078, 0.08, bevel=0.018)
        with T.on(f"shin.{k}"):
            T.cyl(skin, mx((0.08, 0, 0.1), s), 0.045, 0.07, bevel=0.008)
        with T.on(f"foot.{k}"):
            T.rbox(sneaker, mx((0.082, 0.03, 0.045), s), (0.13, 0.21, 0.08), 0.035)
            T.rbox(sneaker, mx((0.082, 0.03, 0.012), s), (0.135, 0.215, 0.024), 0.01)
            T.rbox(sred, mx((0.082 + 0.066 * s, 0.0, 0.05), s), (0.01, 0.08, 0.03), 0.005, rot=(0, 0, 0))
            T.rbox(sred, mx((0.082, -0.075, 0.05), s), (0.06, 0.012, 0.05), 0.005)
    return rig(j)


BUILDERS = {"kuma": kuma, "dino": dino, "gaviao": gaviao, "coxinha": coxinha, "cria": cria}
