"""Pilotos esculpidos por SDF. Cada função devolve (modelo, esferas, materiais, limites, extra).
Pose: "pe" (de pé, para menus e folhas) ou um dicionário de kart (sentado a conduzir).
O piloto olha para +Y. Os materiais terminam em _fur/_fabric/etc. para o Godot lhes dar textura."""
from __future__ import annotations

import numpy as np

from rig import Body, norm
from sdf import (V, Model, basis_from, capsule, chain, cylinder, ellipsoid, mirror_x, plane, rbox, rot_euler,
                 shell, sphere, torus, wave_noise, worley, inter, offset, union)

# lugar do piloto num kart "padrão" (cada kart pode trocar)
KART_STD = dict(seat=(0, -0.30, 0.50), grip=(0, 0.20, 0.80), grip_half=0.12, grip_axis=(1, 0, 0),
                pedal_y=0.62, pedal_z=0.36)


def pose_body(b: Body, pose, **kw):
    if pose == "pe":
        return b.stand(**kw)
    k = dict(KART_STD)
    k.update(pose)
    return b.drive(k["seat"], k["grip"], k["grip_half"], k["grip_axis"], k["pedal_y"], k["pedal_z"],
                   lean_back=k.get("lean", 8.0))


def head_frame(j):
    """Eixos da cabeça: para a frente (+Y) e para cima, a partir do pescoço."""
    up = norm(j["head"] - j["neck"])
    fwd = norm(np.cross(np.cross(up, V(0, 1, 0)), up) * -1)
    if fwd[1] < 0:
        fwd = -fwd
    right = norm(np.cross(fwd, up))
    return fwd, up, right


def hp(j, x, y, z):
    """Ponto no espaço da cabeça: x para a esquerda do piloto, y para a frente, z para cima."""
    fwd, up, right = head_frame(j)
    return j["head"] - right * x + fwd * y + up * z


def mitten(m: Model, mat, wrist, fore_dir, size, grip=True, pad_mat=None):
    """Mão fechada (luva/pata): palma + 4 dedos dobrados + polegar. size ~ raio da palma."""
    f = norm(fore_dir)
    side = norm(np.cross(f, V(0, 0, 1)))
    if np.linalg.norm(np.cross(f, V(0, 0, 1))) < 0.2:
        side = V(1, 0, 0)
    down = norm(np.cross(side, f))
    c = V(wrist) + f * size * 1.1
    R = np.stack([side, f, -down], 1)
    m.add(mat, ellipsoid(c, (size * 1.0, size * 1.15, size * 0.75), R), k=size * 0.6)
    for i in range(4):
        o = (i - 1.5) * size * 0.52
        base = c + side * o + f * size * 0.95
        tip = base + (f * 0.35 + down * 0.9 if grip else f * 0.9 + down * 0.2) * size * 0.95
        m.add(mat, capsule(base, tip, size * 0.27, size * 0.24), k=size * 0.25)
    t0 = c + side * size * 0.9 + f * size * 0.1
    m.add(mat, capsule(t0, t0 + f * size * 0.6 - side * size * 0.15 + down * 0.3 * size, size * 0.28, size * 0.25),
          k=size * 0.25)
    if pad_mat:
        m.add(pad_mat, ellipsoid(c + down * size * 0.55, (size * 0.6, size * 0.6, size * 0.25), R), k=0.0)


def paw(m: Model, mat, pad, wrist, fore_dir, r):
    """Pata de peluche: bola achatada com polegar curto e almofada na palma."""
    f = norm(fore_dir)
    side = norm(np.cross(f, V(0, 0, 1))) if abs(f[2]) < 0.95 else V(1, 0, 0)
    up = norm(np.cross(f, side))
    c = V(wrist) + f * r * 0.9
    R = np.stack([side, f, up], 1)
    m.add(mat, ellipsoid(c, (r * 1.05, r * 1.1, r * 0.85), R), k=r * 0.5)
    m.add(mat, ellipsoid(c + side * r * 0.85 + f * r * 0.1, (r * 0.35, r * 0.45, r * 0.35), R), k=r * 0.3)
    m.add(pad, ellipsoid(c - up * r * 0.62 + f * r * 0.1, (r * 0.62, r * 0.68, r * 0.25), R), k=0.0)


def eye_pair(sph, j, x, y, z, r, iris, look=(0, 1, -0.15), name="eye"):
    for s, k in ((1, "L"), (-1, "R")):
        c = hp(j, s * x, y, z)
        fwd, up, right = head_frame(j)
        d = fwd * look[1] + up * look[2] + right * s * look[0]
        sph.append(dict(name=f"{name}{k}", c=c.tolist(), r=r, dir=norm(d).tolist(), mat=f"eye_{iris}"))


def lids(m: Model, mat, j, x, y, z, r, upper_drop=0.25, tilt=0.0, lower=0.15, thick=0.006, k=0.01):
    """Pálpebras: cascas à volta do olho cortadas por planos. upper_drop 0..0.5 fecha o olho de cima;
    tilt (rad) > 0 desce a pálpebra do lado do nariz (ar determinado/zangado); lower sobe a de baixo (sorriso)."""
    fwd, up, right = head_frame(j)
    for s in (1, -1):
        c = hp(j, s * x, y, z)
        sh = shell(sphere(c, r + thick), thick)
        nose_dir = right * s
        n = norm(up * np.cos(tilt) + nose_dir * np.sin(tilt))
        ou = r * (1.0 - 2 * upper_drop)
        top = lambda P, c=c, n=n, ou=ou: ou - (P - c) @ n
        m.add(mat, inter(sh, top, 0.004), k=k)
        ol = r * (1.0 - 2 * lower)
        bot = lambda P, c=c, ol=ol: ol + (P - c) @ up
        m.add(mat, inter(sh, bot, 0.004), k=k)


def patch(base_f, region_f, lift=0.003):
    """Camada colada à pele (manchas, barriga, máscara): a pele inchada 'lift' só dentro da região."""
    return inter(offset(base_f, lift), region_f, 0.004)


# ============================================================================== KUMA (peluche)
def kuma(pose="pe"):
    m = Model("kuma")
    b = Body(hip_h=0.30, pelvis_w=0.07, torso=0.19, neck=0.035, head_up=0.19, head_fwd=0.015,
             shoulder_w=0.115, shoulder_dz=-0.02, upper=0.11, fore=0.10, thigh=0.12, shin=0.11, foot_h=0.05)
    pose_body(b, pose, **({"arm_out": 24, "elbow": 30} if pose == "pe" else {}))
    if pose != "pe":
        pass
    j = b.j
    fur, cream, gi, belt, thread, nose = "pelo_fur", "creme_fur", "gi_fabric", "faixa_fabric", "linha", "nariz"
    # ---- cabeça: crânio + bochechas fofas + focinho
    H = 0.19
    m.add(fur, ellipsoid(hp(j, 0, 0, 0), (H * 1.08, H * 0.98, H * 0.95)))
    for s in (1, -1):
        m.add(fur, sphere(hp(j, s * 0.085, 0.07, -0.075), 0.105), k=0.06)
        # orelhas redondas com concha creme
        ec = hp(j, s * 0.15, -0.01, 0.135)
        m.add(fur, ellipsoid(ec, (0.072, 0.045, 0.07)), k=0.03)
        cup = ec + head_frame(j)[0] * 0.04
        m.sub(fur, ellipsoid(cup, (0.046, 0.022, 0.044)), k=0.012)
        m.add(cream, ellipsoid(cup - head_frame(j)[0] * 0.012, (0.044, 0.012, 0.042)), k=0.0)
    mz = hp(j, 0, 0.155, -0.065)
    m.add(cream, ellipsoid(mz, (0.088, 0.075, 0.062)), k=0.0)
    m.add(nose, ellipsoid(hp(j, 0, 0.228, -0.04), (0.034, 0.022, 0.024)), k=0.0)
    # boca bordada: linha do nariz para baixo e sorriso de lado (ranhura + linha escura)
    mouth = [hp(j, 0, 0.228, -0.06), hp(j, 0, 0.226, -0.085)]
    smile = [hp(j, x, 0.22 - abs(x) * 0.5, -0.09 + x * x * 9) for x in np.linspace(-0.045, 0.045, 7)]
    groove = chain(mouth + [], [0.006] * len(mouth))
    groove2 = chain(smile, [0.006] * len(smile))
    m.sub(cream, groove, k=0.004).sub(cream, groove2, k=0.004)
    m.add(thread, chain(mouth, [0.0045] * 2)).add(thread, chain(smile, [0.0045] * len(smile)))
    # costura central do crânio (testa até à nuca) e à volta do focinho
    seam = [hp(j, 0, H * np.cos(a) * 0.98, H * 0.95 * np.sin(a)) for a in np.linspace(0.45, 2.7, 14)]
    m.sub(fur, chain(seam, [0.004] * len(seam)), k=0.004)
    # olhos de botão e sobrancelhas bordadas (determinado)
    sph = []
    for s, k in ((1, "L"), (-1, "R")):
        c = hp(j, s * 0.07, 0.168, 0.015)
        sph.append(dict(name=f"btn{k}", c=c.tolist(), r=0.03, dir=norm(head_frame(j)[0] + V(s * 0.25, 0, 0)).tolist(),
                        scale=[1, 1, 0.6], mat="botao"))
        m.sub(fur, sphere(c, 0.028), k=0.01)
        b0, b1 = hp(j, s * 0.11, 0.155, 0.075), hp(j, s * 0.035, 0.175, 0.058)
        m.add(thread, capsule(b0, b1, 0.007, 0.0085), k=0.0)
    # ---- corpo em pera, quimono (gi), faixa preta
    pel, ch = j["pelvis"], j["chest"]
    torso = union(ellipsoid(pel + V(0, 0.0, 0.07), (0.145, 0.125, 0.15)), ellipsoid(ch, (0.125, 0.105, 0.09)),
                  k=0.06)
    m.add(fur, torso, k=0.04)
    m.add(fur, capsule(ch, j["head"] - V(0, 0, 0.12), 0.07), k=0.05)
    m.add(gi, offset(torso, 0.016), k=0.0)
    m.add(gi, ellipsoid(pel + V(0, 0.0, -0.01), (0.16, 0.14, 0.1)), k=0.04)   # aba do casaco por cima das calças
    m.displace(gi, lambda P: 0.0025 * np.sin(P[:, 2] * 90 + np.sin(P[:, 0] * 40) * 2.5) * (0.5 + 0.5 * wave_noise(P, 12)))
    # gola em V: corte limpo a mostrar o pelo do peito, com a lapela grossa a acompanhar os dois lados
    top = ch + V(0, 0.095, 0.075)
    bottom = pel + V(0, 0.13, 0.05)
    vplane = lambda P: (np.abs(P[:, 0] - ch[0]) - (P[:, 2] - bottom[2]) * 0.55)
    front = lambda P: -(P[:, 1] - (ch[1] + 0.03))
    m.sub(gi, inter(inter(vplane, front), lambda P: bottom[2] - P[:, 2], 0.01), k=0.008)
    for s in (1, -1):
        a = top + V(s * 0.075, -0.015, 0.0)
        m.add(gi, capsule(a, bottom + V(-s * 0.012 * 0, 0, 0), 0.017, 0.014), k=0.012)
    m.add(cream, ellipsoid(ch + V(0, 0.085, -0.01), (0.07, 0.03, 0.09)), k=0.0)
    wz = pel[2] + 0.04
    belt_ring = inter(shell(ellipsoid(V(pel[0], pel[1], wz), (0.16, 0.14, 0.15)), 0.012),
                      lambda P: np.abs(P[:, 2] - wz) - 0.024, 0.006)
    m.add(belt, belt_ring)
    kn = V(pel[0] + 0.02, pel[1] + 0.145, wz)
    m.add(belt, rbox(kn, (0.03, 0.02, 0.026), 0.012))
    for s in (1, -1):
        m.add(belt, chain([kn, kn + V(s * 0.04, 0.025, -0.06), kn + V(s * 0.05, 0.02, -0.12)], [0.016, 0.015, 0.013]))
    # braços (mangas largas) e patas
    for s, k in ((1, "L"), (-1, "R")):
        sh, el, ha = j["sh" + k], j["el" + k], j["ha" + k]
        m.add(fur, chain([sh, el, ha], [0.055, 0.047, 0.045]), k=0.04)
        cuff = ha + norm(el - ha) * 0.045
        m.add(gi, chain([sh, el, cuff], [0.07, 0.066, 0.064]), k=0.02)
        m.sub(gi, sphere(cuff + norm(ha - el) * 0.01, 0.05), k=0.01)
        paw(m, fur, cream, ha - norm(ha - el) * 0.005, ha - el, 0.04)
        hip, kn_, ft = j["hip" + k], j["kn" + k], j["ft" + k]
        m.add(fur, chain([hip, kn_, ft], [0.07, 0.06, 0.055]), k=0.05)
        m.add(gi, chain([hip, kn_, ft + norm(kn_ - ft) * 0.05], [0.085, 0.075, 0.07]), k=0.02)
        fd = norm(V(0, 1, 0) if pose == "pe" else norm(ft - kn_) * 0.3 + V(0, 1, 0))
        foot = ft + fd * 0.03 - V(0, 0, 0.015)
        m.add(fur, ellipsoid(foot, (0.058, 0.085, 0.05)), k=0.03)
        # almofada da planta do pé com "feijões"
        sole_c = foot - V(0, 0, 0.0) + fd * 0.0
        Rf = basis_from(V(0, 0, 1))
        m.add(cream, ellipsoid(foot + fd * 0.083 * 0 - V(0, 0, 0.03), (0.042, 0.06, 0.02)), k=0.0)
    mats = {
        fur: dict(color="#c98a4c", rough=0.9), cream: dict(color="#eee0c6", rough=0.9),
        gi: dict(color="#f4f1ea", rough=0.85), belt: dict(color="#18161a", rough=0.7),
        thread: dict(color="#3b1f14", rough=0.8), nose: dict(color="#3a1c12", rough=0.25, coat=0.8),
        "botao": dict(color="#120c0a", rough=0.08, coat=1.0),
    }
    lo, hi = b.bounds(0.22)
    return m, sph, mats, (lo, hi), b





# ============================================================================== DINO (mascote do ITM)
def dino(pose="pe"):
    m = Model("dino")
    b = Body(hip_h=0.34, pelvis_w=0.1, torso=0.22, neck=0.07, head_up=0.16, head_fwd=0.07, shoulder_w=0.125,
             shoulder_dz=-0.03, upper=0.085, fore=0.08, thigh=0.13, shin=0.13, foot_h=0.06, lean=0.03)
    pose_body(b, pose, **({"arm_out": 30, "elbow": 55} if pose == "pe" else {}))
    j = b.j
    sk, belly, spk, mouth, spot, pink, white = "pele_dino", "barriga", "espinhos", "boca", "manchas", "rosa", "dentes"
    pel, ch = j["pelvis"], j["chest"]
    torso = union(ellipsoid(pel + V(0, 0, 0.08), (0.175, 0.16, 0.2)), ellipsoid(ch, (0.14, 0.13, 0.11)), k=0.08)
    tail_pts = [pel + V(0, -0.12, 0.0), pel + V(0, -0.3, -0.07), pel + V(0.04, -0.46, -0.13),
                pel + V(0.12, -0.58, -0.14), pel + V(0.2, -0.64, -0.12)]
    if pose != "pe":
        tail_pts = [pel + V(0, -0.12, 0.03), pel + V(0, -0.28, 0.0), pel + V(0.08, -0.4, 0.04),
                    pel + V(0.18, -0.46, 0.1), pel + V(0.26, -0.47, 0.15)]
    tail = chain(tail_pts, [0.11, 0.085, 0.06, 0.035, 0.015])
    neck = capsule(ch + V(0, 0.01, 0.05), j["head"] - V(0, 0.04, 0.08), 0.1, 0.09)
    H = j["head"]
    head = union(ellipsoid(hp(j, 0, 0, 0), (0.165, 0.16, 0.15)),
                 ellipsoid(hp(j, 0, 0.13, -0.035), (0.135, 0.15, 0.095)),
                 ellipsoid(hp(j, 0, 0.11, -0.12), (0.12, 0.13, 0.06)), k=0.06)
    body = union(torso, tail, neck, head, k=0.07)
    m.add(sk, body)
    # sobrancelhas de pele e bochechas
    for s in (1, -1):
        m.add(sk, ellipsoid(hp(j, s * 0.085, 0.11, 0.118), (0.055, 0.035, 0.022), rot_euler(0, s * 22, 0)), k=0.03)
    # boca aberta num sorriso largo: fenda em U à volta do focinho, interior vermelho, língua e dentes
    smile = []
    for x in np.linspace(-0.12, 0.12, 13):
        u = x / 0.12
        smile.append(hp(j, x, 0.255 - u * u * 0.13, -0.085 + u * u * 0.045))
    gap = chain(smile, [0.022 if abs(i - 6) < 5 else 0.012 for i in range(13)])
    m.sub(sk, gap, k=0.012)
    m.add(mouth, ellipsoid(hp(j, 0, 0.13, -0.09), (0.11, 0.12, 0.045)))
    m.add(pink, ellipsoid(hp(j, 0, 0.17, -0.1), (0.06, 0.07, 0.02)), k=0.0)
    for i, x in enumerate(np.linspace(-0.09, 0.09, 8)):
        u = x / 0.12
        tp = hp(j, x, 0.245 - u * u * 0.13, -0.068 + u * u * 0.045)
        m.add(white, capsule(tp, tp + V(0, 0.004, -0.022), 0.011, 0.003))
    for s in (1, -1):
        m.sub(sk, sphere(hp(j, s * 0.035, 0.275, 0.005), 0.012), k=0.006)
        m.add(pink, patch(body, sphere(hp(j, s * 0.12, 0.16, -0.045), 0.04), 0.003))
    sph = []
    eye_pair(sph, j, 0.085, 0.115, 0.065, 0.05, "4a2a14", look=(0.06, 1, 0.22))
    for s in (1, -1):
        m.sub(sk, sphere(hp(j, s * 0.085, 0.115, 0.065), 0.052), k=0.012)
    lids(m, sk, j, 0.085, 0.115, 0.065, 0.05, upper_drop=0.06, tilt=-0.15, lower=0.32)
    # barriga mais clara com riscas (placas) e manchas nas costas
    belly_reg = ellipsoid(pel + V(0, 0.13, 0.12), (0.13, 0.1, 0.24))
    m.add(belly, patch(body, belly_reg, 0.004))
    m.sub(belly, lambda P: np.abs(((P[:, 2] - pel[2]) * 22.0) % 1.0 - 0.5) / 22.0 - 0.0045, k=0.003)
    rng = np.random.default_rng(3)
    for i in range(14):
        a = rng.uniform(0.6, 2.5)
        zz = rng.uniform(-0.05, 0.35)
        c = pel + V(np.cos(a) * 0.17, -np.sin(a) * 0.15, zz)
        m.add(spot, patch(body, sphere(c, rng.uniform(0.025, 0.045)), 0.002))
    for i, t in enumerate(np.linspace(0.2, 0.9, 5)):
        k_ = int(t * (len(tail_pts) - 1))
        c = tail_pts[k_] + (tail_pts[min(k_ + 1, len(tail_pts) - 1)] - tail_pts[k_]) * 0.5 + V(0.04, 0, 0.03)
        m.add(spot, patch(body, sphere(c, 0.03), 0.002))
    # espinhos amarelos ao longo das costas e cauda
    spine = [hp(j, 0, -0.02, 0.16), hp(j, 0, -0.12, 0.1), ch + V(0, -0.12, 0.1), ch + V(0, -0.15, -0.04),
             pel + V(0, -0.16, 0.12)] + tail_pts[1:-1]
    sizes = [0.04, 0.05, 0.06, 0.065, 0.06, 0.05, 0.04, 0.03]
    for i, (pt, sz) in enumerate(zip(spine, sizes)):
        out = norm(V(0, -0.6, 1.0) if i < 5 else V(0, -0.2, 1.0))
        m.add(spk, capsule(pt - out * 0.02, pt + out * sz, sz * 0.45, sz * 0.06), k=0.01)
    # braços pequenos com 3 dedos e garras, pernas fortes com 3 dedos
    for s, k in ((1, "L"), (-1, "R")):
        sh, el, ha = j["sh" + k], j["el" + k], j["ha" + k]
        m.add(sk, chain([sh, el, ha], [0.045, 0.038, 0.034]), k=0.04)
        mitten(m, sk, ha, ha - el, 0.03, grip=pose != "pe")
        hip, kn, ft = j["hip" + k], j["kn" + k], j["ft" + k]
        m.add(sk, chain([hip, kn, ft], [0.09, 0.075, 0.06]), k=0.06)
        fwd = V(0, 1, 0)
        foot = ft + fwd * 0.04 - V(0, 0, 0.025)
        m.add(sk, ellipsoid(foot, (0.07, 0.1, 0.045)), k=0.04)
        for t in (-1, 0, 1):
            toe = foot + V(t * 0.04, 0.085, -0.005)
            m.add(sk, sphere(toe, 0.028), k=0.02)
            m.add(white, capsule(toe + V(0, 0.015, 0), toe + V(0, 0.04, -0.01), 0.014, 0.006), k=0.0)
    mats = {sk: dict(color="#1f4fb5", rough=0.45, coat=0.3), belly: dict(color="#5cc0f0", rough=0.5),
            spk: dict(color="#ffd21f", rough=0.35, coat=0.4), mouth: dict(color="#8a1420", rough=0.5),
            spot: dict(color="#7ccdf3", rough=0.45), pink: dict(color="#ff6f9a", rough=0.5),
            white: dict(color="#fbf8f0", rough=0.25), "eye_4a2a14": dict(color="#ffffff")}
    lo, hi = b.bounds(0.3)
    return m, sph, mats, (lo - V(0.2, 0.5, 0), hi + V(0.2, 0, 0)), b


# ============================================================================== GAVIÃO
def gaviao(pose="pe"):
    m = Model("gaviao")
    b = Body(hip_h=0.42, pelvis_w=0.08, torso=0.23, neck=0.06, head_up=0.16, head_fwd=0.03, shoulder_w=0.14,
             shoulder_dz=-0.02, upper=0.15, fore=0.14, thigh=0.15, shin=0.17, foot_h=0.05)
    pose_body(b, pose, **({"arm_out": 20, "elbow": 35} if pose == "pe" else {}))
    j = b.j
    blk, wht, brn, beak, beak_t, leg, claw = ("penas_preto_fur", "penas_branco_fur", "calca_fur", "bico", "bico_ponta",
                                              "pernas", "unhas")
    pel, ch = j["pelvis"], j["chest"]
    torso = union(ellipsoid(ch + V(0, 0.02, -0.04), (0.16, 0.14, 0.16)), ellipsoid(pel + V(0, 0, 0.05), (0.14, 0.12, 0.13)),
                  k=0.07)
    head = union(ellipsoid(hp(j, 0, 0, 0), (0.145, 0.155, 0.14)),
                 ellipsoid(hp(j, 0, 0.06, -0.06), (0.11, 0.1, 0.07)), k=0.05)
    neck = capsule(ch, j["head"] - V(0, 0, 0.06), 0.085, 0.08)
    body = union(torso, head, neck, k=0.06)
    m.add(blk, body)
    # peito e cabeça brancos (camadas), máscara preta pelos olhos
    m.add(wht, patch(body, ellipsoid(ch + V(0, 0.12, -0.03), (0.12, 0.08, 0.17)), 0.004))
    m.add(wht, patch(body, ellipsoid(hp(j, 0, 0.05, -0.01), (0.16, 0.14, 0.16)), 0.004))
    for s in (1, -1):
        mask = capsule(hp(j, s * 0.06, 0.12, 0.03), hp(j, s * 0.15, -0.04, -0.02), 0.035, 0.02)
        m.add(blk, patch(body, mask, 0.0065), k=0.0)
    # sobrancelha óssea saliente (olhar de ave de rapina)
    for s in (1, -1):
        m.add(wht, ellipsoid(hp(j, s * 0.065, 0.11, 0.07), (0.055, 0.04, 0.022), rot_euler(0, -s * 18, s * 8)), k=0.02)
    # bico em gancho: cera amarela, maxila curva e ponta escura, mandíbula por baixo
    m.add(beak, ellipsoid(hp(j, 0, 0.13, 0.0), (0.05, 0.035, 0.04)), k=0.02)
    hook = [hp(j, 0, 0.14, 0.0), hp(j, 0, 0.2, -0.01), hp(j, 0, 0.245, -0.04), hp(j, 0, 0.25, -0.075)]
    m.add(beak, chain(hook, [0.045, 0.034, 0.02, 0.006]), k=0.02)
    m.add(beak_t, inter(chain(hook, [0.0455, 0.0345, 0.0205, 0.0065]), sphere(hook[3], 0.035), 0.004))
    m.add(beak, chain([hp(j, 0, 0.13, -0.035), hp(j, 0, 0.2, -0.05)], [0.03, 0.012]), k=0.015)
    for s in (1, -1):
        m.sub(beak, sphere(hp(j, s * 0.02, 0.18, 0.012), 0.006), k=0.004)
    # crista de penas na nuca
    for i, a in enumerate(np.linspace(-0.6, 0.6, 5)):
        base = hp(j, a * 0.08, -0.1, 0.08 - abs(a) * 0.05)
        tip = hp(j, a * 0.12, -0.2, 0.05 - abs(a) * 0.04)
        m.add(blk, capsule(base, tip, 0.03, 0.006), k=0.02)
    sph = []
    eye_pair(sph, j, 0.068, 0.1, 0.03, 0.04, "e8a018", look=(0.05, 1, -0.12))
    for s in (1, -1):
        m.sub(blk, sphere(hp(j, s * 0.068, 0.1, 0.03), 0.042), k=0.01)
        m.sub(wht, sphere(hp(j, s * 0.068, 0.1, 0.03), 0.042), k=0.01)
    lids(m, blk, j, 0.068, 0.1, 0.03, 0.04, upper_drop=0.3, tilt=0.4, lower=0.22, thick=0.005)
    # asas-braço: braço preto, penas primárias em leque para trás, mão de penas
    for s, k in ((1, "L"), (-1, "R")):
        sh, el, ha = j["sh" + k], j["el" + k], j["ha" + k]
        m.add(blk, chain([sh, el, ha], [0.06, 0.05, 0.042]), k=0.05)
        mitten(m, blk, ha, ha - el, 0.035, grip=pose != "pe")
        fd = norm(ha - el)
        back = norm(V(s * 0.3, -1.0, -0.6))
        for i in range(5):
            t = 0.15 + i * 0.2
            root = el + (ha - el) * t
            tip = root + back * (0.11 + i * 0.03) + fd * 0.03 * i
            m.add(blk, capsule(root, tip, 0.03, 0.008), k=0.012)
            m.add(wht, inter(capsule(root, tip, 0.0305, 0.0085), sphere(tip, 0.035), 0.004))
        hip, kn, ft = j["hip" + k], j["kn" + k], j["ft" + k]
        # calças de penas castanhas (desfiadas) até ao joelho, canela amarela com escamas
        m.add(brn, chain([hip, kn + (kn - hip) * 0.15], [0.085, 0.07]), k=0.03)
        for i in range(6):
            a = i / 6 * 2 * np.pi
            c = kn + V(np.cos(a) * 0.055, np.sin(a) * 0.055, -0.02)
            m.add(brn, capsule(c + V(0, 0, 0.05), c - V(0, 0, 0.03), 0.028, 0.008), k=0.01)
        m.add(leg, capsule(kn, ft, 0.035, 0.03), k=0.0)
        m.sub(leg, lambda P, kn=kn: np.abs(((P[:, 2] - kn[2]) * 45.0) % 1.0 - 0.5) / 45.0 - 0.003, k=0.002)
        for ang in (-25, 0, 25):
            r = np.radians(ang)
            d = V(np.sin(r), np.cos(r), -0.25)
            t0 = ft + V(0, 0.01, -0.02)
            t1 = t0 + d * 0.08
            m.add(leg, capsule(t0, t1, 0.022, 0.017), k=0.015)
            m.add(claw, capsule(t1, t1 + d * 0.035 - V(0, 0, 0.02), 0.015, 0.003))
        m.add(leg, capsule(ft, ft + V(0, -0.06, -0.02), 0.02, 0.015), k=0.015)
    # cauda em leque
    for i, a in enumerate(np.linspace(-0.5, 0.5, 5)):
        root = pel + V(a * 0.08, -0.1, 0.0)
        tip = pel + V(a * 0.2, -0.3, -0.12 if pose == "pe" else 0.05)
        m.add(blk, capsule(root, tip, 0.04, 0.012), k=0.02)
        m.add(wht, inter(capsule(root, tip, 0.0405, 0.0125), sphere(tip, 0.04), 0.004))
    mats = {blk: dict(color="#1d1c22", rough=0.6), wht: dict(color="#f2efe8", rough=0.7),
            brn: dict(color="#7a4a26", rough=0.75), beak: dict(color="#f2b632", rough=0.3, coat=0.5),
            beak_t: dict(color="#2a2420", rough=0.3), leg: dict(color="#e8b93a", rough=0.45),
            claw: dict(color="#1a1614", rough=0.25, coat=0.6)}
    lo, hi = b.bounds(0.32)
    return m, sph, mats, (lo - V(0, 0.1, 0), hi), b


# ============================================================================== COXINHA
def coxinha(pose="pe"):
    m = Model("coxinha")
    crust, crumb, chick, cat, nap, limb, shoe, sole, mouth, pink, tongue = (
        "massa", "pao", "frango", "catupiry", "guardanapo_fabric", "pele_coxinha", "tenis", "sola", "boca", "bochecha",
        "lingua")
    # gota: esferas encadeadas do fundo até ao bico, o bico tomba para trás e para o lado
    N = 14
    pts, rad = [], []
    for i in range(N):
        t = i / (N - 1)
        pts.append(V(0.05 * t * t, -0.06 * t * t, 0.33 + 0.55 * t))
        rad.append(0.25 * (1 - t) ** 0.85 + 0.03)
    body = chain(pts, rad)
    body = union(body, ellipsoid(V(0, 0, 0.3), (0.255, 0.24, 0.2)), k=0.08)
    m.add(crust, body)
    # crosta de pão ralado: grão grosso (worley) e fino
    m.displace(crust, lambda P: -0.0045 * (1.0 - np.clip(worley(P, 0.016) / 0.009, 0, 1)) + 0.0012 * wave_noise(P, 90))
    m.add(crumb, inter(offset(body, 0.004), lambda P: worley(P + 3.1, 0.03) - 0.006, 0.002))
    # cara: olhos grandes, sobrancelhas, boca aberta em D com língua, bochechas
    face = lambda x, z: V(x, 0.0, z)

    class J:  # cabeça fictícia para reaproveitar eye_pair/lids (centro do corpo à altura dos olhos)
        pass
    jj = {"head": V(0, 0.0, 0.5), "neck": V(0, 0.0, 0.2)}
    sph = []
    eye_pair(sph, jj, 0.072, 0.178, 0.0, 0.055, "3a2414", look=(0.05, 1, 0.05))
    for s in (1, -1):
        m.sub(crust, sphere(hp(jj, s * 0.072, 0.178, 0.0), 0.057), k=0.01)
        m.sub(crumb, sphere(hp(jj, s * 0.072, 0.178, 0.0), 0.066), k=0.01)
    lids(m, crust, jj, 0.072, 0.178, 0.0, 0.055, upper_drop=0.05, tilt=-0.2, lower=0.3, thick=0.007)
    for s in (1, -1):
        m.add(crust, capsule(hp(jj, s * 0.12, 0.16, 0.09), hp(jj, s * 0.04, 0.19, 0.1), 0.011, 0.009), k=0.01)
        m.add(pink, patch(body, sphere(hp(jj, s * 0.135, 0.16, -0.065), 0.04), 0.005))
    mc = hp(jj, 0, 0.215, -0.095)
    dmouth = inter(ellipsoid(mc, (0.06, 0.06, 0.05)), lambda P, mc=mc: P[:, 2] - (mc[2] + 0.005), 0.01)
    m.sub(crust, dmouth, k=0.01).sub(crumb, dmouth, k=0.01)
    m.add(mouth, ellipsoid(mc - V(0, 0.03, 0.0), (0.055, 0.05, 0.045)))
    m.add(tongue, ellipsoid(mc + V(0, 0.0, -0.03), (0.035, 0.03, 0.014)), k=0.0)
    m.add(cat, rbox(mc + V(0, 0.012, 0.0), (0.04, 0.012, 0.006), 0.004))   # dentes de cima
    # dentada do lado direito: crosta cortada com marcas dos dentes, frango desfiado e catupiry a escorrer
    bc = V(-0.2, 0.05, 0.6)
    bite = union(*[sphere(bc + V(0, (i - 1) * 0.045, (i - 1) * 0.02), 0.07) for i in range(3)], k=0.02)
    m.sub(crust, bite, k=0.008).sub(crumb, bite, k=0.008)
    for i in range(7):
        a = np.radians(-70 + i * 23)
        tp = bc + V(0.045, np.cos(a) * 0.095, np.sin(a) * 0.09)
        m.sub(crust, sphere(tp, 0.022), k=0.005)
    m.add(chick, inter(offset(body, -0.012), sphere(bc, 0.11), 0.01))
    m.displace(chick, lambda P: 0.003 * np.sin(P[:, 1] * 160 + 3 * np.sin(P[:, 2] * 60)))
    drip = [bc + V(0.02, 0.04, -0.07), bc + V(0.035, 0.05, -0.11), bc + V(0.04, 0.055, -0.15)]
    m.add(cat, chain(drip, [0.024, 0.016, 0.013]), k=0.01).add(cat, sphere(drip[-1] - V(0, 0, 0.012), 0.017), k=0.01)
    m.add(cat, ellipsoid(bc + V(0.005, 0.0, -0.03), (0.05, 0.06, 0.035)), k=0.02)
    # guardanapo de papel com folhos à volta do fundo
    def nap_f(P):
        a = np.arctan2(P[:, 1], P[:, 0])
        edge = 0.26 + 0.018 * np.sin(a * 13)
        return np.maximum(np.abs(body(P) - 0.012) - 0.004, P[:, 2] - edge)
    m.add(nap, nap_f)
    m.displace(nap, lambda P: 0.003 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 26) * np.clip((P[:, 2] - 0.1) * 8, 0, 1))
    # braços finos com luvas de mão (pele da coxinha) e pernas com ténis
    for s in (1, -1):
        sh = V(s * 0.22, 0.03, 0.43)
        el = sh + V(s * 0.09, 0.03, -0.07)
        ha = el + V(s * 0.04, 0.06, -0.08)
        if True:
            el = sh + V(s * 0.1, 0.02, 0.02)
            ha = el + V(s * 0.03, 0.04, 0.09) if s > 0 else el + V(s * 0.06, 0.06, -0.08)
        m.add(limb, chain([sh, el, ha], [0.034, 0.03, 0.028]), k=0.02)
        m.add("luva", capsule(ha - norm(ha - el) * 0.03, ha, 0.038, 0.036), k=0.0)
        mitten(m, "luva", ha, ha - el, 0.036, grip=s < 0)
        hip = V(s * 0.09, 0.0, 0.14)
        ft = V(s * 0.11, 0.03, 0.065)
        m.add(limb, chain([hip, ft], [0.032, 0.028]), k=0.02)
        sc = ft + V(0, 0.03, -0.03)
        m.add(shoe, ellipsoid(sc + V(0, 0, 0.01), (0.05, 0.08, 0.04)), k=0.02)
        m.add(sole, inter(ellipsoid(sc - V(0, 0, 0.003), (0.054, 0.084, 0.04)), lambda P, sc=sc: P[:, 2] - (sc[2] - 0.012), 0.004))
        for i in range(3):
            lc = sc + V(0, 0.01 + i * 0.022, 0.045 - i * 0.008)
            m.add("atacador", capsule(lc - V(0.018, 0, 0), lc + V(0.018, 0, 0), 0.005), k=0.0)
    mats = {crust: dict(color="#c97a26", rough=0.75), crumb: dict(color="#e6a854", rough=0.85),
            chick: dict(color="#f0d7a6", rough=0.7), cat: dict(color="#fbf6e8", rough=0.25, coat=0.5),
            nap: dict(color="#fafafa", rough=0.9), limb: dict(color="#e8b06a", rough=0.6),
            shoe: dict(color="#2fa84f", rough=0.45), sole: dict(color="#f4f2ec", rough=0.6),
            "atacador": dict(color="#ffffff", rough=0.6), mouth: dict(color="#6a1420", rough=0.5),
            pink: dict(color="#f08a6a", rough=0.6), "luva": dict(color="#fbfbf8", rough=0.55), tongue: dict(color="#ff7f8f", rough=0.4, coat=0.4)}
    return m, sph, mats, (V(-0.45, -0.35, -0.02), V(0.45, 0.4, 0.98))


# ============================================================================== CRIA DO RIO (base humana)
def human_head(m, j, skin, hair_mat, brow_mat, mouth_mat, teeth_mat, iris, expr):
    """Cabeça humana do estilo A: crânio, maxilar, maçãs do rosto, nariz, orelhas, órbitas, pálpebras, boca."""
    cran = ellipsoid(hp(j, 0, 0, 0), (0.158, 0.165, 0.168))
    face = union(cran, ellipsoid(hp(j, 0, 0.045, -0.075), (0.125, 0.115, 0.095)),
                 sphere(hp(j, 0, 0.115, -0.13), 0.036), k=0.05)
    for s in (1, -1):
        face = union(face, sphere(hp(j, s * 0.075, 0.095, -0.025), 0.05), k=0.04)
    m.add(skin, face)
    # sobrancelha óssea suave
    for s in (1, -1):
        m.add(skin, capsule(hp(j, s * 0.09, 0.125, 0.06), hp(j, s * 0.02, 0.15, 0.055), 0.02, 0.018), k=0.03)
    # nariz
    m.add(skin, capsule(hp(j, 0, 0.16, 0.035), hp(j, 0, 0.19, -0.022), 0.015, 0.024), k=0.02)
    for s in (1, -1):
        m.add(skin, sphere(hp(j, s * 0.021, 0.172, -0.03), 0.015), k=0.012)
        m.sub(skin, sphere(hp(j, s * 0.011, 0.18, -0.046), 0.006), k=0.004)
    # orelhas com concha
    for s in (1, -1):
        ec = hp(j, s * 0.158, -0.005, -0.01)
        m.add(skin, ellipsoid(ec, (0.022, 0.038, 0.05), rot_euler(0, 0, s * 15)), k=0.015)
        m.sub(skin, ellipsoid(ec + V(s * 0.012, 0.006, 0.004), (0.011, 0.024, 0.033)), k=0.006)
    # olhos
    ex, ey, ez, er = 0.058, 0.122, 0.018, 0.037
    sph = []
    eye_pair(sph, j, ex, ey, ez, er, iris, look=(0.05, 1, -0.06))
    for s in (1, -1):
        m.sub(skin, sphere(hp(j, s * ex, ey, ez), er * 1.05), k=0.012)
    lids(m, skin, j, ex, ey, ez, er, upper_drop=expr.get("drop", 0.28), tilt=expr.get("tilt", 0.25),
         lower=expr.get("lower", 0.2), thick=0.0055)
    # sobrancelhas (pelos)
    for s in (1, -1):
        rise = expr.get("brow", 0.0) * (1 if s > 0 else 0.3)
        pts = [hp(j, s * 0.098, 0.128, 0.068 + rise), hp(j, s * 0.062, 0.148, 0.074 + rise * 0.7),
               hp(j, s * 0.026, 0.156, 0.06)]
        m.add(brow_mat, chain(pts, [0.0075, 0.0095, 0.0085]), k=0.0)
    # boca: sorriso de lado (um canto mais alto), dentes de cima à mostra
    sm = []
    for x in np.linspace(-0.056, 0.056, 11):
        sm.append(hp(j, x, 0.158 - x * x * 8, -0.08 + x * x * 11 + x * expr.get("smirk", 0.35)))
    m.sub(skin, chain(sm, [0.006, 0.01] + [0.015] * 7 + [0.01, 0.006]), k=0.006)
    m.add(mouth_mat, ellipsoid(hp(j, 0, 0.12, -0.082), (0.055, 0.035, 0.024)))
    m.add(teeth_mat, inter(ellipsoid(hp(j, 0, 0.13, -0.074), (0.034, 0.03, 0.012)),
                           lambda P: -(P @ head_frame(j)[1]) + hp(j, 0, 0, -0.08) @ head_frame(j)[1], 0.003))
    m.add(skin, chain([hp(j, x, 0.163 - x * x * 9, -0.093 + x * x * 10) for x in np.linspace(-0.03, 0.03, 5)],
                      [0.008] * 5), k=0.01)
    return cran, sph


def cria(pose="pe"):
    m = Model("cria")
    b = Body(hip_h=0.47, pelvis_w=0.08, torso=0.21, neck=0.07, head_up=0.18, head_fwd=0.015, shoulder_w=0.145,
             shoulder_dz=-0.025, upper=0.16, fore=0.145, thigh=0.2, shin=0.2, foot_h=0.055)
    pose_body(b, pose, **({"arm_out": 16, "elbow": 25} if pose == "pe" else {}))
    j = b.j
    skin, hair, brow, mouth, teeth = "pele", "cabelo", "sobrancelha", "boca", "dentes"
    shirt, trim, shorts, sock, flip, gold, strap = ("camisola_fabric", "debrum_fabric", "calcao_fabric", "meia_fabric",
                                                    "chinelo", "ouro", "tira")
    cran, sph = human_head(m, j, skin, hair, brow, mouth, teeth, "3a2414",
                           dict(drop=0.27, tilt=0.22, lower=0.24, brow=0.012, smirk=0.18))
    # cabelo oxigenado rapado ("nevado") com degradê e risca na lateral
    fwd, up, right = head_frame(j)
    def hair_f(P):
        q = P - j["head"]
        yl, zl = q @ fwd, q @ up
        thick = 0.003 + 0.006 * np.clip((zl + 0.0) / 0.12, 0, 1)
        zth = -0.03 + 0.75 * np.maximum(yl, 0) + 0.45 * np.minimum(yl, 0)
        return np.maximum(cran(P) - thick, (zth - zl))
    m.add(hair, hair_f)
    m.displace(hair, lambda P: 0.0012 * wave_noise(P, 260))
    m.sub(hair, capsule(hp(j, -0.16, 0.05, 0.035), hp(j, -0.165, -0.06, 0.02), 0.0035), k=0.002)
    m.sub(hair, capsule(hp(j, -0.163, -0.02, 0.0), hp(j, -0.162, -0.09, -0.01), 0.003), k=0.002)
    # corpo
    pel, ch = j["pelvis"], j["chest"]
    torso = union(ellipsoid(ch, (0.15, 0.1, 0.12)), ellipsoid(pel + V(0, 0.005, 0.1), (0.13, 0.095, 0.1)),
                  ellipsoid(pel, (0.125, 0.09, 0.085)), k=0.06)
    m.add(skin, torso).add(skin, capsule(ch, j["head"] - V(0, 0, 0.1), 0.05), k=0.03)
    # camisola vermelha com gola e punhos pretos
    tee = offset(torso, 0.012)
    m.add(shirt, inter(tee, lambda P: (pel[2] + 0.035) - P[:, 2], 0.01))
    for s, k in ((1, "L"), (-1, "R")):
        sh, el = j["sh" + k], j["el" + k]
        sl_end = sh + (el - sh) * 0.62
        m.add(shirt, capsule(sh, sl_end, 0.062, 0.058), k=0.03)
        m.add(trim, inter(shell(capsule(sh, sl_end + (el - sh) * 0.01, 0.063, 0.059), 0.004),
                          sphere(sl_end, 0.065), 0.003))
    nb = ch + V(0, 0.0, 0.1)
    m.add(trim, torus(nb + V(0, 0.01, -0.012), 0.058, 0.009, rot_euler(-12, 0, 0)))
    m.sub(shirt, sphere(nb + V(0, 0.02, 0.01), 0.055), k=0.01)
    # pregas na camisola
    m.displace(shirt, lambda P: 0.002 * np.sin(P[:, 2] * 70 + 3 * np.sin(P[:, 0] * 25)) * (0.6 + 0.4 * wave_noise(P, 15)))
    # braços e mãos
    for s, k in ((1, "L"), (-1, "R")):
        sh, el, ha = j["sh" + k], j["el" + k], j["ha" + k]
        m.add(skin, chain([sh, el, ha], [0.046, 0.039, 0.031]), k=0.03)
        mitten(m, skin, ha, ha - el, 0.03, grip=pose != "pe")
        if k == "R":
            m.add(gold, torus(ha - norm(ha - el) * 0.012, 0.034, 0.006, basis_from(ha - el)))
    # calção preto com riscas brancas, meias brancas altas com riscas vermelhas, chinelos
    for s, k in ((1, "L"), (-1, "R")):
        hip, kn, ft = j["hip" + k], j["kn" + k], j["ft" + k]
        m.add(skin, chain([hip, kn, ft], [0.068, 0.05, 0.036]), k=0.04)
        hem = hip + (kn - hip) * 0.62
        m.add(shorts, capsule(hip, hem, 0.088, 0.078), k=0.03)
        side = V(s, 0, 0)
        for t in (-0.012, 0.012):
            a = hip + side * 0.086 + V(0, t, 0.02)
            m.add(trim if False else "risca", capsule(a, hem + side * 0.078 + V(0, t, 0.006), 0.0045), k=0.0)
        sock_top = ft + (kn - ft) * 0.72
        m.add(sock, capsule(ft, sock_top, 0.041, 0.043), k=0.0)
        for i in range(2):
            z0 = ft + (kn - ft) * (0.6 + i * 0.05)
            m.add("risca_meia", inter(shell(capsule(ft, sock_top, 0.0435, 0.0455), 0.002),
                                      lambda P, z0=z0: np.abs(P[:, 2] - z0[2]) - 0.006, 0.002))
        fd = V(0, 1, 0) if pose == "pe" else norm(V(0, 1, 0) + (ft - kn) * 0.5)
        foot = ft + fd * 0.045 - V(0, 0, 0.03)
        m.add(sock, ellipsoid(foot, (0.042, 0.085, 0.034)), k=0.03)
        sole_c = foot - V(0, 0, 0.03)
        m.add(flip, rbox(sole_c, (0.05, 0.1, 0.011), 0.008), k=0.0)
        toe = foot + fd * 0.06 + V(0, 0, -0.012)
        for t in (1, -1):
            m.add(strap, chain([toe, foot + V(t * 0.043, -0.0, -0.012)], [0.008, 0.008]), k=0.0)
    m.add(shorts, ellipsoid(pel + V(0, 0, 0.01), (0.14, 0.105, 0.1)), k=0.04)
    # fio de ouro grosso com medalha (elos alternados)
    nb2 = ch + V(0, 0.0, 0.085)
    pts = []
    for t in np.linspace(0, 2 * np.pi, 36, endpoint=False):
        drop = 0.1 * max(0.0, np.sin(t)) ** 1.6
        pts.append(nb2 + V(np.cos(t) * 0.085, np.sin(t) * 0.07 + 0.012, -drop))
    for i, pnt in enumerate(pts):
        tg = pts[(i + 1) % len(pts)] - pts[i - 1]
        Rl = basis_from(np.cross(tg, V(0, 0, 1)) if i % 2 == 0 else V(0, 0, 1) - tg * 0.0, tg)
        if i % 2:
            Rl = basis_from(np.cross(np.cross(tg, V(0, 0, 1)), tg), tg)
        m.add(gold, torus(pnt, 0.0085, 0.0028, Rl))
    low = nb2 + V(0, 0.07 + 0.012 + 0.025, -0.1 - 0.03)
    m.add(gold, cylinder(low, 0.026, 0.004, 0.002, basis_from(V(0, 1, 0.25))))
    m.add(gold, torus(low, 0.019, 0.0025, basis_from(V(0, 1, 0.25))))
    mats = {skin: dict(color="#8a5534", rough=0.5), hair: dict(color="#f2e6c4", rough=0.8),
            brow: dict(color="#2a1a12", rough=0.8), mouth: dict(color="#5a1218", rough=0.6),
            teeth: dict(color="#fbf8f2", rough=0.2), shirt: dict(color="#d7192a", rough=0.7),
            trim: dict(color="#141416", rough=0.7), shorts: dict(color="#141416", rough=0.75),
            "risca": dict(color="#f4f4f2", rough=0.7), sock: dict(color="#f4f4f2", rough=0.85),
            "risca_meia": dict(color="#d7192a", rough=0.8), flip: dict(color="#1d1d20", rough=0.5),
            strap: dict(color="#2fa84f", rough=0.5), gold: dict(color="#f2c230", rough=0.2, metal=1.0)}
    lo, hi = b.bounds(0.22)
    return m, sph, mats, (lo, hi), b


BUILDERS = {"kuma": kuma, "dino": dino, "gaviao": gaviao, "coxinha": coxinha, "cria": cria}
