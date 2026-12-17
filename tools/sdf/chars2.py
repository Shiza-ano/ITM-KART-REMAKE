"""Pilotos v2, estilo jogo: formas robustas e simples, cabeça grande (~40 % da altura), mãos e pés grandes,
peças separadas por material, CARA PINTADA por shader (sem globos oculares). Cada builder devolve também a
descrição da cara (face) para o Godot: centro e eixos da cabeça + parâmetros da expressão."""
from __future__ import annotations

import numpy as np

from chars import KART_STD, head_frame, hp, pose_body
from rig import Body, norm
from sdf import (V, Model, basis_from, capsule, chain, cylinder, ellipsoid, inter, offset, rbox, rot_euler, shell,
                 sphere, torus, union, wave_noise, worley)


def to_godot(v):
    v = V(v)
    return [float(v[0]), float(v[2]), float(-v[1])]


def face_spec(j, mat, **p):
    fwd, up, _ = head_frame(j)
    d = dict(head_c=to_godot(j["head"]), head_fwd=to_godot(fwd), head_up=to_godot(up))
    d.update(p)
    return {mat: d}


def big_hand(m, mat, wrist, fore, r, grip=False):
    """Mão de luva grande e simples: palma redonda, dedos juntos num bloco, polegar."""
    f = norm(fore)
    side = norm(np.cross(f, V(0, 0, 1))) if abs(f[2]) < 0.95 else V(1, 0, 0)
    up = norm(np.cross(f, side))
    c = V(wrist) + f * r * 0.9
    R = np.stack([side, f, up], 1)
    m.add(mat, ellipsoid(c, (r * 1.05, r * 1.0, r * 0.8), R), k=r * 0.3)
    tip = c + f * r * 0.9 - (up * r * 0.7 if grip else up * r * 0.1)
    m.add(mat, capsule(c + f * r * 0.4, tip, r * 0.62, r * 0.5), k=r * 0.3)
    m.add(mat, capsule(c + side * r * 0.75, c + side * r * 1.05 + f * r * 0.55 + up * r * 0.25, r * 0.32, r * 0.28),
          k=r * 0.2)


def chunky_foot(m, mat, ankle, fwd, size, sole_mat=None):
    c = V(ankle) + V(fwd) * size * 0.55 - V(0, 0, size * 0.35)
    R = basis_from(V(0, 0, 1), V(fwd))
    m.add(mat, rbox(c, (size * 0.62, size * 1.0, size * 0.42), size * 0.38, R), k=size * 0.3)
    if sole_mat:
        m.add(sole_mat, rbox(c - V(0, 0, size * 0.33), (size * 0.66, size * 1.04, size * 0.13), size * 0.12, R))


# ============================================================================== KUMA
def kuma(pose="pe"):
    m = Model("kuma2")
    b = Body(hip_h=0.27, pelvis_w=0.075, torso=0.19, neck=0.02, head_up=0.2, head_fwd=0.01, shoulder_w=0.13,
             shoulder_dz=-0.03, upper=0.1, fore=0.09, thigh=0.1, shin=0.1, foot_h=0.06)
    pose_body(b, pose, **({"arm_out": 22, "elbow": 25} if pose == "pe" else {}))
    j = b.j
    fur, cream, gi, belt, nose, face = "pelo", "creme", "quimono", "faixa", "nariz", "face_kuma"
    m.add(face, ellipsoid(hp(j, 0, 0, 0), (0.205, 0.185, 0.18)))
    m.add(face, ellipsoid(hp(j, 0, 0.04, -0.07), (0.19, 0.16, 0.12)), k=0.06)
    for s in (1, -1):
        ec = hp(j, s * 0.15, -0.02, 0.14)
        m.add(fur, ellipsoid(ec, (0.07, 0.05, 0.068)))
        m.add(cream, ellipsoid(ec + head_frame(j)[0] * 0.025, (0.045, 0.03, 0.044)))
    m.add(cream, ellipsoid(hp(j, 0, 0.15, -0.075), (0.085, 0.06, 0.06)))
    m.add(nose, ellipsoid(hp(j, 0, 0.2, -0.055), (0.035, 0.025, 0.026)))
    # boca bordada no focinho: linha do nariz para baixo e sorriso de lado
    m.add(nose, capsule(hp(j, 0, 0.205, -0.075), hp(j, 0, 0.2, -0.098), 0.005))
    sm = [hp(j, x, 0.198 - abs(x) * 0.6, -0.1 + x * x * 12 + x * 0.25) for x in np.linspace(-0.035, 0.035, 7)]
    m.add(nose, chain(sm, [0.0055] * 7))
    pel, ch = j["pelvis"], j["chest"]
    torso = union(rbox(ch + V(0, 0, -0.02), (0.15, 0.12, 0.1), 0.09), rbox(pel + V(0, 0, 0.04), (0.15, 0.125, 0.1), 0.09),
                  k=0.06)
    m.add(gi, torso)
    m.add(fur, ellipsoid(ch + V(0, 0.085, 0.03), (0.06, 0.04, 0.07)))   # peito a espreitar na gola
    m.sub(gi, inter(lambda P: np.abs(P[:, 0] - ch[0]) - (P[:, 2] - (ch[2] - 0.09)) * 0.55,
                    lambda P: -(P[:, 1] - (ch[1] + 0.05)), 0.01), k=0.01)
    for s in (1, -1):
        m.add(gi, capsule(ch + V(s * 0.07, 0.1, 0.08), ch + V(0, 0.13, -0.08), 0.024, 0.02), k=0.01)
    wz = pel[2] + 0.07
    m.add(belt, inter(rbox(V(pel[0], pel[1], wz), (0.162, 0.137, 0.03), 0.03),
                      lambda P: -1.0 + 0 * P[:, 0], 0.0))
    kn = V(0.02, pel[1] + 0.14, wz)
    m.add(belt, rbox(kn, (0.04, 0.025, 0.035), 0.02))
    for s in (1, -1):
        m.add(belt, chain([kn, kn + V(s * 0.045, 0.02, -0.09)], [0.022, 0.02]))
    for s, k in ((1, "L"), (-1, "R")):
        sh, el, ha = j["sh" + k], j["el" + k], j["ha" + k]
        m.add(gi, chain([sh, el, ha - norm(ha - el) * 0.03], [0.065, 0.07, 0.072]), k=0.03)
        big_hand(m, fur, ha - norm(ha - el) * 0.02, ha - el, 0.05, grip=pose != "pe")
        m.add(cream, ellipsoid(ha + norm(ha - el) * 0.04 - V(0, 0, 0.03), (0.035, 0.03, 0.012)))
        hip, kne, ft = j["hip" + k], j["kn" + k], j["ft" + k]
        m.add(gi, chain([hip, kne, ft + V(0, 0, 0.02)], [0.075, 0.072, 0.07]), k=0.03)
        chunky_foot(m, fur, ft, V(0, 1, 0) if pose == "pe" else norm(V(0, 1, 0.3)), 0.07, cream)
    mats = {fur: dict(color="#c98a4c", rough=0.85), cream: dict(color="#f2e4c8", rough=0.85),
            gi: dict(color="#f7f4ee", rough=0.8), belt: dict(color="#1a181c", rough=0.6),
            nose: dict(color="#3a1c12", rough=0.3, coat=0.6), face: dict(color="#c98a4c", rough=0.85)}
    fc = face_spec(j, face, base_color="#c98a4c", eye=[0.072, 0.025, 0.03, 0.036], eye_style=1, lid_angle=0.0,
                   lid_cut=1.0, brow=[0.018, 0.6, 0.009, 1], brow_color="#3b1f14", mouth=[-0.1, 0.026, 0.0, 0.25],
                   mouth_style=1, blush=[0.12, -0.05, 0.03, 0.0])
    return m, [], mats, b.bounds(0.25), b, fc


# ============================================================================== DINO (com boné amarelo e óculos rosa)
def dino(pose="pe"):
    m = Model("dino2")
    b = Body(hip_h=0.3, pelvis_w=0.1, torso=0.2, neck=0.04, head_up=0.19, head_fwd=0.05, shoulder_w=0.15,
             shoulder_dz=-0.04, upper=0.09, fore=0.09, thigh=0.11, shin=0.11, foot_h=0.06)
    pose_body(b, pose, **({"arm_out": 30, "elbow": 45} if pose == "pe" else {}))
    j = b.j
    sk, belly, spk, spot, cap, glass, lens, claw, face = ("pele_dino", "barriga", "espinho", "manchas", "bone",
                                                         "oculos", "lentes", "garras", "face_dino")
    pel, ch = j["pelvis"], j["chest"]
    m.add(face, union(ellipsoid(hp(j, 0, 0, 0.01), (0.19, 0.18, 0.165)),
                      ellipsoid(hp(j, 0, 0.12, -0.07), (0.165, 0.15, 0.1)), k=0.07))
    body = union(ellipsoid(pel + V(0, 0, 0.08), (0.18, 0.16, 0.19)), ellipsoid(ch, (0.15, 0.13, 0.11)), k=0.08)
    tail_pts = [pel + V(0, -0.12, 0.0), pel + V(0, -0.3, -0.06), pel + V(0.08, -0.45, -0.1), pel + V(0.18, -0.52, -0.09)]
    if pose != "pe":
        tail_pts = [pel + V(0, -0.12, 0.04), pel + V(0.02, -0.28, 0.02), pel + V(0.12, -0.38, 0.06), pel + V(0.22, -0.4, 0.12)]
    tail = chain(tail_pts, [0.1, 0.075, 0.045, 0.02], k=0.04)
    m.add(sk, union(body, tail, capsule(ch, j["head"] - V(0, 0, 0.1), 0.09), k=0.05))
    m.add(belly, inter(offset(body, 0.006), ellipsoid(pel + V(0, 0.14, 0.12), (0.12, 0.1, 0.22)), 0.01))
    for z in np.linspace(-0.04, 0.26, 6):
        m.sub(belly, capsule(pel + V(-0.15, 0.2, z), pel + V(0.15, 0.2, z), 0.006), k=0.004)
    rng = np.random.default_rng(4)
    for i in range(9):
        a = rng.uniform(0.8, 2.4)
        c = pel + V(np.cos(a) * 0.17, -np.sin(a) * 0.15, rng.uniform(0.0, 0.3))
        m.add(spot, inter(offset(body, 0.004), sphere(c, rng.uniform(0.03, 0.05)), 0.006))
    for i, (pt, sz) in enumerate(zip([ch + V(0, -0.13, 0.04), pel + V(0, -0.17, 0.14), tail_pts[1] + V(0, 0, 0.07)],
                                     [0.09, 0.08, 0.06])):
        o = norm(V(0, -0.7, 1.0))
        m.add(spk, capsule(pt, pt + o * sz, sz * 0.55, sz * 0.12), k=0.01)
    # boné amarelo virado para a frente com botão, óculos de sol rosa com hastes
    capc = hp(j, 0, -0.01, 0.1)
    fwd, up, right = head_frame(j)
    m.add(cap, inter(ellipsoid(capc, (0.19, 0.185, 0.15)), lambda P: (capc @ up - 0.0) - P @ up + 0.0 - 0.0 if False else -(P - capc) @ up, 0.02))
    m.add(cap, rbox(hp(j, 0, 0.17, 0.115), (0.13, 0.09, 0.012), 0.012, np.stack([right, fwd, up], 1) @ rot_euler(-10, 0, 0)), k=0.02)
    m.add(cap, sphere(capc + up * 0.15, 0.025))
    m.add(glass, rbox(hp(j, 0, 0.165, 0.045), (0.15, 0.02, 0.04), 0.02, np.stack([right, fwd, up], 1)))
    for s in (1, -1):
        m.add(lens, ellipsoid(hp(j, s * 0.072, 0.182, 0.045), (0.06, 0.012, 0.038)))
        m.add(glass, capsule(hp(j, s * 0.15, 0.16, 0.055), hp(j, s * 0.185, 0.02, 0.06), 0.012))
    for s, k in ((1, "L"), (-1, "R")):
        sh, el, ha = j["sh" + k], j["el" + k], j["ha" + k]
        m.add(sk, chain([sh, el, ha], [0.045, 0.04, 0.038]), k=0.03)
        big_hand(m, sk, ha, ha - el, 0.042, grip=pose != "pe")
        f = norm(ha - el)
        for t in (-1, 0, 1):
            tip = ha + f * 0.1 + V(t * 0.025, 0, 0) * (1 if abs(f[0]) < 0.7 else 0)
            m.add(claw, capsule(tip - f * 0.01, tip + f * 0.025, 0.012, 0.005))
        hip, kne, ft = j["hip" + k], j["kn" + k], j["ft" + k]
        m.add(sk, chain([hip, kne, ft], [0.085, 0.07, 0.062]), k=0.04)
        fd = V(0, 1, 0) if pose == "pe" else norm(V(0, 1, 0.3))
        chunky_foot(m, sk, ft, fd, 0.08)
        for t in (-1, 0, 1):
            c = ft + fd * 0.12 + V(t * 0.035, 0, -0.03)
            m.add(claw, capsule(c, c + fd * 0.03, 0.016, 0.007))
    mats = {sk: dict(color="#2357c4", rough=0.55), belly: dict(color="#3fb0ea", rough=0.6),
            spk: dict(color="#ffd21f", rough=0.5), spot: dict(color="#7ccdf3", rough=0.55),
            cap: dict(color="#ffcf1f", rough=0.6), glass: dict(color="#ff5fa0", rough=0.3, coat=0.6),
            lens: dict(color="#1d1630", rough=0.05, coat=1.0, metal=0.3), claw: dict(color="#bfe8ff", rough=0.4),
            face: dict(color="#2357c4", rough=0.55)}
    fc = face_spec(j, face, base_color="#2357c4", eye=[0.07, 0.045, 0.04, 0.03], eye_style=1, lid_cut=1.0,
                   brow=[0.0, 0.0, 0.0, 0], mouth=[-0.095, 0.085, 0.045, 0.12], mouth_style=0,
                   mouth_color="#7a1020", blush=[0.13, -0.06, 0.03, 0.7], face_on=1.0, hide_eyes=1)
    return m, [], mats, (b.bounds(0.3)[0] - V(0.1, 0.4, 0), b.bounds(0.3)[1] + V(0.1, 0, 0)), b, fc


# ============================================================================== GAVIÃO
def gaviao(pose="pe"):
    m = Model("gaviao2")
    b = Body(hip_h=0.32, pelvis_w=0.08, torso=0.21, neck=0.03, head_up=0.19, head_fwd=0.02, shoulder_w=0.15,
             shoulder_dz=-0.03, upper=0.12, fore=0.11, thigh=0.1, shin=0.13, foot_h=0.05)
    pose_body(b, pose, **({"arm_out": 18, "elbow": 30} if pose == "pe" else {}))
    j = b.j
    blk, wht, brn, beak, tipm, leg, claw, face = ("penas_pretas", "penas_brancas", "calca_penas", "bico", "bico_ponta",
                                                  "pernas", "garras", "face_gaviao")
    pel, ch = j["pelvis"], j["chest"]
    m.add(face, union(ellipsoid(hp(j, 0, 0, 0), (0.175, 0.17, 0.17)), ellipsoid(hp(j, 0, 0.05, -0.08), (0.14, 0.12, 0.09)),
                      k=0.05))
    # topo da cabeça e nuca pretos (capacete de penas) com crista
    fwd, up, right = head_frame(j)
    hood = inter(ellipsoid(hp(j, 0, -0.012, 0.012), (0.182, 0.178, 0.175)),
                 lambda P: (hp(j, 0, 0, 0.06) - P) @ up + (P - j["head"]) @ fwd * 0.55, 0.02)
    m.add(blk, hood)
    for a in (-1, 0, 1):
        m.add(blk, capsule(hp(j, a * 0.06, -0.12, 0.1), hp(j, a * 0.1, -0.24, 0.07 - abs(a) * 0.03), 0.04, 0.012), k=0.02)
    m.add(beak, union(ellipsoid(hp(j, 0, 0.15, -0.01), (0.06, 0.06, 0.05)),
                      chain([hp(j, 0, 0.17, -0.005), hp(j, 0, 0.25, -0.02), hp(j, 0, 0.27, -0.075)], [0.048, 0.03, 0.01], k=0.03),
                      k=0.03))
    m.add(tipm, inter(offset(chain([hp(j, 0, 0.25, -0.02), hp(j, 0, 0.27, -0.075)], [0.03, 0.01]), 0.002),
                      sphere(hp(j, 0, 0.27, -0.075), 0.035), 0.004))
    m.add(beak, ellipsoid(hp(j, 0, 0.17, -0.06), (0.045, 0.05, 0.02)), k=0.0)
    torso = union(rbox(ch + V(0, 0.01, -0.03), (0.16, 0.13, 0.12), 0.1), rbox(pel + V(0, 0, 0.04), (0.14, 0.12, 0.09), 0.08),
                  k=0.06)
    m.add(blk, torso)
    m.add(wht, inter(offset(torso, 0.006), ellipsoid(ch + V(0, 0.14, -0.06), (0.11, 0.08, 0.17)), 0.01))
    for s, k in ((1, "L"), (-1, "R")):
        sh, el, ha = j["sh" + k], j["el" + k], j["ha" + k]
        m.add(blk, chain([sh, el, ha], [0.06, 0.055, 0.05]), k=0.03)
        big_hand(m, blk, ha, ha - el, 0.048, grip=pose != "pe")
        bk = norm(V(s * 0.25, -1.0, -0.7))
        for i in range(3):
            root = el + (ha - el) * (0.1 + i * 0.35)
            tip = root + bk * (0.13 + i * 0.02)
            m.add(blk, capsule(root, tip, 0.04, 0.015), k=0.02)
            m.add(wht, inter(offset(capsule(root, tip, 0.04, 0.015), 0.002), sphere(tip, 0.04), 0.006))
        hip, kne, ft = j["hip" + k], j["kn" + k], j["ft" + k]
        m.add(brn, chain([hip, kne], [0.09, 0.085]), k=0.03)
        for i in range(5):
            a = i / 5 * 2 * np.pi
            c = kne + V(np.cos(a) * 0.06, np.sin(a) * 0.06, -0.02)
            m.add(brn, capsule(c + V(0, 0, 0.04), c - V(0, 0, 0.035), 0.035, 0.012), k=0.015)
        m.add(leg, capsule(kne, ft, 0.04, 0.035))
        for ang in (-28, 0, 28):
            r = np.radians(ang)
            d = V(np.sin(r), np.cos(r), -0.15)
            t1 = ft + V(0, 0, -0.02) + d * 0.085
            m.add(leg, capsule(ft + V(0, 0, -0.02), t1, 0.026, 0.022), k=0.015)
            m.add(claw, capsule(t1, t1 + d * 0.035 - V(0, 0, 0.02), 0.018, 0.004))
    for a in (-1, 0, 1):
        m.add(blk, capsule(pel + V(a * 0.06, -0.1, 0.02), pel + V(a * 0.13, -0.27, -0.08 if pose == "pe" else 0.06), 0.05, 0.02), k=0.02)
    mats = {blk: dict(color="#24232b", rough=0.6), wht: dict(color="#f6f3ec", rough=0.7), brn: dict(color="#8a5530", rough=0.7),
            beak: dict(color="#ffbe2e", rough=0.4, coat=0.4), tipm: dict(color="#3a2a20", rough=0.35),
            leg: dict(color="#f2c03c", rough=0.5), claw: dict(color="#2a2026", rough=0.3, coat=0.5),
            face: dict(color="#f6f3ec", rough=0.7)}
    fc = face_spec(j, face, base_color="#f6f3ec", eye=[0.07, 0.035, 0.04, 0.042], eye_style=0, lid_angle=0.5, lid_cut=0.78,
                   look=[0.1, -0.05], pupil=0.6, iris_color="#e8a018", brow=[0.002, 0.7, 0.013, 1], brow_color="#24232b",
                   mouth=[-0.2, 0.0, 0.0, 0.0], mouth_style=2, blush=[0.1, -0.05, 0.03, 0.0])
    return m, [], mats, b.bounds(0.32), b, fc


# ============================================================================== COXINHA
def coxinha(pose="pe"):
    m = Model("coxinha2")
    crust, chick, cat, nap, limb, glove, shoe, sole, face = ("massa", "frango", "catupiry", "guardanapo", "pernas",
                                                             "luvas", "tenis", "sola", "face_coxinha")
    N = 12
    pts, rad = [], []
    for i in range(N):
        t = i / (N - 1)
        pts.append(V(0.06 * t ** 3, -0.07 * t ** 3, 0.34 + 0.6 * t))
        rad.append(0.26 * (1 - t) ** 1.05 + 0.022)
    body = union(chain(pts, rad, k=0.08), ellipsoid(V(0, 0, 0.32), (0.265, 0.25, 0.21)), k=0.08)
    m.add(face, body)
    m.displace(face, lambda P: -0.003 * (1.0 - np.clip(worley(P, 0.022) / 0.01, 0, 1)))
    m.add("pao", inter(offset(body, 0.004), lambda P: worley(P + 3.1, 0.035) - 0.007, 0.002))
    bc = V(-0.2, 0.06, 0.62)
    bite = union(*[sphere(bc + V(0, (i - 1) * 0.05, (i - 1) * 0.02), 0.075) for i in range(3)], k=0.02)
    m.sub(face, bite, k=0.01)
    m.sub("pao", bite, k=0.01)
    for i in range(6):
        a = np.radians(-60 + i * 24)
        m.sub(face, sphere(bc + V(0.05, np.cos(a) * 0.1, np.sin(a) * 0.095), 0.025), k=0.005)
    m.add(chick, inter(offset(body, -0.014), sphere(bc, 0.115), 0.01))
    m.displace(chick, lambda P: 0.0035 * np.sin(P[:, 1] * 140 + 3 * np.sin(P[:, 2] * 50)))
    drip = [bc + V(0.02, 0.05, -0.075), bc + V(0.035, 0.06, -0.12), bc + V(0.04, 0.065, -0.16)]
    m.add(cat, union(chain(drip, [0.026, 0.018, 0.015], k=0.01), sphere(drip[-1] - V(0, 0, 0.012), 0.02),
                     ellipsoid(bc + V(0.01, 0.0, -0.035), (0.05, 0.065, 0.035)), k=0.015))

    def nap_f(P):
        a = np.arctan2(P[:, 1], P[:, 0])
        edge = 0.25 + 0.022 * np.sin(a * 11)
        return np.maximum(np.abs(body(P) - 0.014) - 0.006, P[:, 2] - edge)
    m.add(nap, nap_f)
    for s in (1, -1):
        sh = V(s * 0.24, 0.03, 0.42)
        el = sh + V(s * 0.1, 0.02, -0.02)
        ha = el + (V(s * 0.03, 0.03, 0.1) if s > 0 else V(s * 0.05, 0.06, -0.08))
        m.add(limb, chain([sh, el, ha], [0.035, 0.032, 0.03]), k=0.02)
        m.add(glove, capsule(ha - norm(ha - el) * 0.035, ha, 0.045, 0.042), k=0.0)
        big_hand(m, glove, ha, ha - el, 0.048, grip=False)
        hip = V(s * 0.09, 0.0, 0.14)
        ft = V(s * 0.11, 0.02, 0.07)
        m.add(limb, chain([hip, ft], [0.036, 0.032]), k=0.02)
        chunky_foot(m, shoe, ft + V(0, 0, 0.0), V(0, 1, 0), 0.075, sole)
    mats = {"pao": dict(color="#eab160", rough=0.8), crust: dict(color="#cf7f2a", rough=0.75), chick: dict(color="#f2d9a8", rough=0.7),
            cat: dict(color="#fdf8ec", rough=0.3, coat=0.5), nap: dict(color="#fbfbfa", rough=0.85),
            limb: dict(color="#e8b06a", rough=0.6), glove: dict(color="#ffffff", rough=0.55),
            shoe: dict(color="#2fb34f", rough=0.45), sole: dict(color="#f6f4ee", rough=0.6),
            face: dict(color="#cf7f2a", rough=0.75)}
    jj = {"head": V(0, 0.0, 0.52), "neck": V(0, 0.0, 0.2)}
    fc = face_spec(jj, face, base_color="#cf7f2a", eye=[0.075, 0.0, 0.05, 0.062], eye_style=0, lid_cut=1.0,
                   look=[-0.05, 0.05], pupil=0.6, iris_color="#3a2414", brow=[0.025, -0.25, 0.011, 1],
                   brow_color="#6a3510", mouth=[-0.11, 0.06, 0.048, 0.0], mouth_style=0, mouth_color="#6a1420",
                   blush=[0.135, -0.075, 0.035, 0.75])
    return m, [], mats, (V(-0.45, -0.35, -0.02), V(0.45, 0.4, 0.98)), None, fc


# ============================================================================== CRIA DO RIO (base humana)
def cria(pose="pe"):
    m = Model("cria2")
    b = Body(hip_h=0.34, pelvis_w=0.075, torso=0.2, neck=0.035, head_up=0.2, head_fwd=0.01, shoulder_w=0.15,
             shoulder_dz=-0.03, upper=0.125, fore=0.115, thigh=0.14, shin=0.14, foot_h=0.06)
    pose_body(b, pose, **({"arm_out": 14, "elbow": 20} if pose == "pe" else {}))
    j = b.j
    skin, hair, shirt, trim, shorts, stripe, sock, sstripe, flip, strap, gold, face = (
        "pele", "cabelo", "camisola", "debrum", "calcao", "risca", "meias", "risca_meia", "chinelo", "tira", "ouro",
        "face_cria")
    fwd, up, right = head_frame(j)
    head = union(ellipsoid(hp(j, 0, 0, 0.01), (0.185, 0.18, 0.19)), ellipsoid(hp(j, 0, 0.03, -0.08), (0.16, 0.15, 0.11)), k=0.06)
    m.add(face, head)
    m.add(face, capsule(hp(j, 0, 0.17, 0.0), hp(j, 0, 0.195, -0.04), 0.018, 0.026), k=0.015)   # nariz
    for s in (1, -1):
        m.add(face, ellipsoid(hp(j, s * 0.18, -0.005, -0.01), (0.025, 0.04, 0.05)), k=0.015)
    # cabelo oxigenado rapado: tampo alto e chato (flat-top), lados em degradê quase rente
    def hair_f(P):
        q = P - j["head"]
        zl, yl = q @ up, q @ fwd
        thick = 0.004 + 0.03 * np.clip((zl - 0.06) / 0.12, 0, 1)   # lados finos, tampo grosso
        line = 0.03 + np.clip(yl, 0, None) * 1.0 - np.clip(-yl, 0, None) * 0.5   # risca da testa e nuca
        d = np.maximum(head(P) - thick, line - zl)
        return np.maximum(d, zl - 0.235)
    m.add(hair, hair_f)
    m.displace(hair, lambda P: 0.0015 * np.sin((P @ fwd) * 220) * np.clip(((P - j["head"]) @ up - 0.12) * 20, 0, 1))
    m.sub(hair, capsule(hp(j, -0.19, 0.06, 0.06), hp(j, -0.2, -0.07, 0.04), 0.005), k=0.003)
    m.sub(hair, capsule(hp(j, -0.198, -0.02, 0.02), hp(j, -0.2, -0.1, 0.01), 0.004), k=0.003)
    pel, ch = j["pelvis"], j["chest"]
    torso = union(rbox(ch + V(0, 0, -0.02), (0.15, 0.1, 0.1), 0.085), rbox(pel + V(0, 0, 0.06), (0.135, 0.095, 0.08), 0.075),
                  k=0.05)
    m.add(skin, capsule(ch, j["head"] - V(0, 0, 0.12), 0.06))
    m.add(shirt, torso)
    m.add(trim, torus(ch + V(0, 0.01, 0.08), 0.068, 0.014, rot_euler(-10, 0, 0)))
    for s, k in ((1, "L"), (-1, "R")):
        sh, el, ha = j["sh" + k], j["el" + k], j["ha" + k]
        sl = sh + (el - sh) * 0.75
        m.add(shirt, capsule(sh, sl, 0.07, 0.065), k=0.03)
        m.add(trim, inter(shell(capsule(sh, sl, 0.072, 0.067), 0.006), sphere(sl, 0.07), 0.004))
        m.add(skin, chain([sh, el, ha], [0.05, 0.045, 0.04]), k=0.03)
        big_hand(m, skin, ha, ha - el, 0.05, grip=pose != "pe")
        if k == "R":
            m.add(gold, torus(ha - norm(ha - el) * 0.02, 0.046, 0.01, basis_from(ha - el)))
        hip, kne, ft = j["hip" + k], j["kn" + k], j["ft" + k]
        m.add(skin, chain([hip, kne, ft], [0.07, 0.055, 0.045]), k=0.03)
        hem = hip + (kne - hip) * 0.7
        m.add(shorts, capsule(hip, hem, 0.09, 0.083), k=0.03)
        side = V(s, 0, 0)
        m.add(stripe, capsule(hip + side * 0.09 + V(0, 0, 0.03), hem + side * 0.083, 0.008))
        st = ft + (kne - ft) * 0.62
        m.add(sock, capsule(ft, st, 0.05, 0.052))
        m.add(sstripe, inter(shell(capsule(ft, st, 0.0525, 0.0545), 0.003), lambda P, st=st: np.abs(P[:, 2] - (st[2] - 0.025)) - 0.01, 0.002))
        fd = V(0, 1, 0) if pose == "pe" else norm(V(0, 1, 0.3))
        chunky_foot(m, sock, ft, fd, 0.072)
        c = ft + fd * 0.04 - V(0, 0, 0.06)
        m.add(flip, rbox(c + fd * 0.0, (0.05, 0.092, 0.016), 0.015, basis_from(V(0, 0, 1), fd)))
        toe = ft + fd * 0.1 - V(0, 0, 0.02)
        for t in (1, -1):
            m.add(strap, capsule(toe, ft + fd * 0.02 + V(t * 0.05, 0, -0.035), 0.011))
    m.add(shorts, rbox(pel + V(0, 0, 0.0), (0.145, 0.105, 0.07), 0.06), k=0.03)
    nb = ch + V(0, 0.0, 0.075)
    pts = [nb + V(np.cos(t) * 0.1, np.sin(t) * 0.1 + 0.025, -0.1 * max(0.0, np.sin(t)) ** 1.5) for t in np.linspace(0, 2 * np.pi, 18, endpoint=False)]
    for i, pnt in enumerate(pts):
        tg = pts[(i + 1) % len(pts)] - pts[i - 1]
        R = basis_from(np.cross(tg, V(0, 0, 1)) if i % 2 == 0 else np.cross(np.cross(tg, V(0, 0, 1)), tg), tg)
        m.add(gold, torus(pnt, 0.014, 0.005, R))
    low = nb + V(0, 0.13 + 0.005, -0.135)
    m.add(gold, cylinder(low, 0.032, 0.006, 0.004, basis_from(V(0, 1, 0.3))))
    mats = {skin: dict(color="#8a5534", rough=0.6), hair: dict(color="#f0d68e", rough=0.75),
            shirt: dict(color="#de1f30", rough=0.65), trim: dict(color="#16161a", rough=0.65),
            shorts: dict(color="#1a1a1e", rough=0.7), stripe: dict(color="#f4f4f2", rough=0.7),
            sock: dict(color="#f6f6f4", rough=0.8), sstripe: dict(color="#de1f30", rough=0.7),
            flip: dict(color="#1d1d20", rough=0.5), strap: dict(color="#2fb34f", rough=0.5),
            gold: dict(color="#f5c630", rough=0.25, metal=1.0), face: dict(color="#8a5534", rough=0.6)}
    fc = face_spec(j, face, base_color="#8a5534", eye=[0.068, 0.03, 0.036, 0.042], eye_style=0, lid_angle=0.35,
                   lid_cut=0.82, look=[0.05, -0.02], pupil=0.62, iris_color="#3a2414", brow=[0.012, 0.45, 0.012, 1],
                   brow_color="#1e130d", mouth=[-0.1, 0.045, 0.024, 0.3], mouth_style=0, mouth_color="#5a1218",
                   blush=[0.1, -0.05, 0.03, 0.0])
    return m, [], mats, b.bounds(0.25), b, fc


BUILDERS = {"kuma": kuma, "dino": dino, "gaviao": gaviao, "coxinha": coxinha, "cria": cria}
