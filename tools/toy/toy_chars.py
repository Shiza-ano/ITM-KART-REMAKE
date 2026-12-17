"""Pilotos v3: montados peça a peça (estilo jogo). Uso dentro de Python com bpy:
    python3 tools/toy/build_toy.py <nome> pe|kart:<kart>"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sdf"))
from rig import Body, ik2, norm  # noqa: E402
import toy as T  # noqa: E402
from mathutils import Vector  # noqa: E402

KART_STD = dict(seat=(0, -0.30, 0.50), grip=(0, 0.20, 0.80), grip_half=0.12, grip_axis=(1, 0, 0), pedal_y=0.62,
                pedal_z=0.36)


def P(v):
    return tuple(float(x) for x in v)


def pose(b: Body, pose, hands=None, **kw):
    if pose == "pe":
        b.stand(**kw)
        if hands:   # alvos das mãos (pose com atitude): {"L": (alvo, polo), "R": ...}
            for k, (tgt, pole) in hands.items():
                sh = b.j["sh" + k]
                el, ha = ik2(sh, np.array(tgt, np.float32), b.p["upper"], b.p["fore"], sh + np.array(pole, np.float32))
                b.j["el" + k], b.j["ha" + k] = el, ha
        return b
    k = dict(KART_STD)
    k.update(pose)
    return b.drive(k["seat"], k["grip"], k["grip_half"], k["grip_axis"], k["pedal_y"], k["pedal_z"],
                   lean_back=k.get("lean", 8.0))


def frame(j):
    up = norm(j["head"] - j["neck"])
    fwd = np.array([0, 1, 0], np.float32)
    fwd = norm(fwd - up * float(np.dot(fwd, up)))
    right = norm(np.cross(fwd, up))
    return fwd, up, right


def H(j, x, y, z):
    fwd, up, right = frame(j)
    return P(j["head"] - right * x + fwd * y + up * z)


def to_godot(v):
    return [float(v[0]), float(v[2]), float(-v[1])]


def face(j, name, **p):
    fwd, up, _ = frame(j)
    d = dict(head_c=to_godot(j["head"]), head_fwd=to_godot(fwd), head_up=to_godot(up))
    d.update(p)
    return {name: d}


# ------------------------------------------------------------------------------------------ peças comuns
def hand(m, wrist, fore, r, grip=False, claws=None, fingers=4):
    f = Vector(P(norm(fore)))
    side = f.cross(Vector((0, 0, 1)))
    if side.length < 0.2:
        side = Vector((1, 0, 0))
    side.normalize()
    up = f.cross(side).normalized()
    R = T.Matrix((side, f, up)).transposed()
    w = Vector(P(wrist))
    c = w + f * r * 0.9
    T.rbox(m, c, (r * 2.0, r * 1.7, r * 1.25), r * 0.55, rot=R)
    for i in range(fingers):
        o = (i - (fingers - 1) / 2) * r * 0.58
        base = c + side * o + f * r * 0.75
        if grip:
            pts = [base, base + f * r * 0.45 + up * r * 0.05, base + f * r * 0.55 - up * r * 0.5]
        else:
            pts = [base, base + f * r * 0.5, base + f * r * 0.85 - up * r * 0.15]
        T.limb(m, [P(p) for p in pts], [r * 0.3, r * 0.28, r * 0.26])
        if claws:
            T.cone(claws, P(pts[-1] + (pts[-1] - pts[-2]).normalized() * r * 0.15), P(pts[-1] + (pts[-1] - pts[-2]).normalized() * r * 0.55), r * 0.18)
    t0 = c + side * r * 0.95 - f * r * 0.1
    T.limb(m, [P(t0), P(t0 + side * r * 0.4 + f * r * 0.45 - up * (r * 0.2 if grip else 0))], [r * 0.34, r * 0.3])


def shoe(m_up, m_sole, ankle, fwd, s, m_lace=None):
    f = Vector(P(norm(fwd)))
    R = T.basis((0, 0, 1), f)
    a = Vector(P(ankle))
    c = a + f * s * 0.55 - Vector((0, 0, s * 0.35))
    T.rbox(m_up, c, (s * 1.2, s * 2.2, s * 0.9), s * 0.38, rot=R)
    T.rbox(m_sole, c - Vector((0, 0, s * 0.42)), (s * 1.3, s * 2.32, s * 0.28), s * 0.12, rot=R)
    if m_lace:
        for i in range(3):
            T.rbox(m_lace, c + f * (s * (0.1 + i * 0.28)) + Vector((0, 0, s * 0.45 - i * s * 0.06)), (s * 0.7, s * 0.12, s * 0.1), s * 0.04, rot=R)


# ============================================================================== CRIA DO RIO (base humana)
def cria(pz="pe"):
    b = Body(hip_h=0.36, pelvis_w=0.075, torso=0.2, neck=0.02, head_up=0.22, head_fwd=0.0, shoulder_w=0.155,
             shoulder_dz=-0.035, upper=0.13, fore=0.12, thigh=0.155, shin=0.145, foot_h=0.075)
    pose(b, pz, arm_out=12, elbow=15, wide=0.05,
         hands={"R": ((-0.2, 0.02, 0.34), (-0.6, -0.3, 0.0))} if pz == "pe" else None)
    j = b.j
    skin = T.mat("pele", "#8d5636", 0.55)
    fm = T.mat("face_cria", "#8d5636", 0.55)
    hair = T.mat("cabelo", "#f2d27a", 0.7)
    red = T.mat("camisola", "#e11f2f", 0.6)
    blk = T.mat("preto", "#18181c", 0.6)
    wht = T.mat("branco", "#f7f7f4", 0.7)
    gold = T.mat("ouro", "#f6c531", 0.22, metal=1.0)
    grn = T.mat("verde", "#2bb34e", 0.5)
    fwd, up, right = frame(j)
    R = T.Matrix((P(-right), P(fwd), P(up))).transposed()
    hc = Vector(P(j["head"]))
    T.ell(fm, P(hc), (0.185, 0.175, 0.19), rot=R)
    T.ell(fm, H(j, 0, 0.165, -0.035), (0.02, 0.022, 0.026), rot=R)           # nariz
    for s_ in (1, -1):
        T.ell(skin, H(j, s_ * 0.18, -0.01, -0.01), (0.028, 0.04, 0.05), rot=R)
    # cabelo oxigenado (faixa à volta, por baixo do boné) + boné preto com pala e botão vermelho
    hb = T.ell(hair, H(j, 0, -0.012, 0.035), (0.19, 0.182, 0.17), rot=R)
    T.cut(hb, H(j, 0, 0, -0.02), P(up))
    capb = T.ell(blk, H(j, 0, -0.015, 0.06), (0.198, 0.19, 0.165), rot=R)
    T.cut(capb, H(j, 0, 0, 0.075), P(up))
    T.rbox(blk, H(j, 0, 0.215, 0.085), (0.25, 0.16, 0.022), 0.01, rot=R @ T._rot((-6, 0, 0)))
    T.ball(red, H(j, 0, -0.015, 0.226), 0.022)
    T.cyl(skin, P(j["neck"] + up * 0.02), 0.055, 0.08)
    pel, ch = j["pelvis"], j["chest"]
    T.rbox(red, P(ch + np.array([0, 0, -0.04])), (0.33, 0.22, 0.28), 0.085, taper=(0.92, 0.95))
    for zz in (-0.13, -0.075, -0.02, 0.035):   # riscas pretas: fatias de uma cópia da camisola 1,5 % maior
        o_ = T.rbox(blk, P(ch + np.array([0, 0, -0.04])), (0.335, 0.224, 0.284), 0.086, taper=(0.92, 0.95))
        T.cut(o_, P(ch + np.array([0, 0, zz - 0.012])), (0, 0, 1))
        T.cut(o_, P(ch + np.array([0, 0, zz + 0.012])), (0, 0, 1), keep_above=False)
    T.torus(blk, P(ch + np.array([0, 0.012, 0.095])), 0.07, 0.016, rot=(-8, 0, 0))
    for s, k in ((1, "L"), (-1, "R")):
        sh, el, ha = j["sh" + k], j["el" + k], j["ha" + k]
        sl = sh + (el - sh) * 0.72
        T.cone(red, P(sh - (el - sh) * 0.15), P(sl), 0.075, 0.068)
        T.torus(blk, P(sh + (el - sh) * 0.35), 0.073, 0.009, rot=T.basis(P(el - sh)))
        T.torus(blk, P(sl), 0.066, 0.012, rot=T.basis(P(el - sh)))
        T.limb(skin, [P(sh + (el - sh) * 0.3), P(el), P(ha)], [0.045, 0.042, 0.037])
        hand(skin, ha, ha - el, 0.042, grip=pz != "pe")
        if k == "L":
            T.torus(gold, P(ha - norm(ha - el) * 0.02), 0.043, 0.01, rot=T.basis(P(ha - el)))
        hip, kn, ft = j["hip" + k], j["kn" + k], j["ft" + k]
        hem = hip + (kn - hip) * 0.62
        T.cone(blk, P(hip + np.array([0, 0, 0.02])), P(hem), 0.088, 0.08)
        T.rbox(wht, P(hip + (hem - hip) * 0.5 + np.array([s * 0.085, 0, 0])), (0.012, 0.03, float(np.linalg.norm(hem - hip)) * 0.9), 0.004)
        T.limb(skin, [P(hem), P(kn), P(ft + np.array([0, 0, 0.05]))], [0.06, 0.05, 0.043])
        top = ft + (kn - ft) * 0.6
        T.cone(wht, P(ft), P(top), 0.05, 0.05)
        T.torus(red, P(top - (top - ft) * 0.1), 0.05, 0.007)
        T.torus(red, P(top - (top - ft) * 0.25), 0.05, 0.007)
        fd = (0, 1, 0) if pz == "pe" else P(norm(np.array([0, 1, 0.3])))
        sock_ft = Vector(P(ft)) + Vector(fd) * 0.04 - Vector((0, 0, 0.03))
        T.rbox(wht, P(sock_ft), (0.085, 0.15, 0.07), 0.034, rot=T.basis((0, 0, 1), fd))
        T.rbox(blk, P(sock_ft - Vector((0, 0, 0.05))), (0.1, 0.18, 0.016), 0.007, rot=T.basis((0, 0, 1), fd))
        T.rbox(red, P(sock_ft - Vector((0, 0, 0.036))), (0.096, 0.176, 0.014), 0.006, rot=T.basis((0, 0, 1), fd))
        toe = sock_ft + Vector(fd) * 0.06 + Vector((0, 0, -0.01))
        for t in (1, -1):
            T.limb(wht, [P(toe), P(sock_ft + Vector((t * 0.045, 0, -0.02)))], [0.011, 0.011])
    T.rbox(blk, P(pel + np.array([0, 0, 0.02])), (0.3, 0.2, 0.13), 0.06)
    # fio de ouro grosso com medalha
    nb = ch + np.array([0, 0.0, 0.085])
    pts = [nb + np.array([math.cos(t) * 0.105, math.sin(t) * 0.1 + 0.02, -0.1 * max(0.0, math.sin(t)) ** 1.5])
           for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    for i, p_ in enumerate(pts):
        tg = Vector(P(pts[(i + 1) % 16] - pts[i - 1]))
        Rl = T.basis(tg.cross(Vector((0, 0, 1))) if i % 2 == 0 else tg.cross(Vector((0, 0, 1))).cross(tg), tg)
        T.torus(gold, P(p_), 0.016, 0.0055, rot=Rl, maj=20, minr=8)
    T.cyl(gold, P(nb + np.array([0, 0.135, -0.13])), 0.034, 0.01, rot=T.basis((0, 1, 0.25)))
    fc = face(j, "face_cria", base_color="#8d5636", eye=[0.066, 0.012, 0.036, 0.046], eye_style=1, lid_angle=0.0,
              lid_cut=1.0, brow=[0.018, 0.25, 0.011, 1], brow_color="#1a110c", mouth=[-0.095, 0.045, 0.022, 0.25],
              mouth_style=0, mouth_color="#5a1218", blush=[0.1, -0.05, 0.03, 0.0])
    return fc, b


# ============================================================================== KUMA (peluche de quimono)
def kuma(pz="pe"):
    b = Body(hip_h=0.27, pelvis_w=0.075, torso=0.19, neck=0.01, head_up=0.22, head_fwd=0.0, shoulder_w=0.14,
             shoulder_dz=-0.04, upper=0.1, fore=0.1, thigh=0.1, shin=0.1, foot_h=0.065)
    pose(b, pz, arm_out=20, elbow=20, wide=0.05,
         hands={"L": ((0.09, 0.17, 0.5), (0.6, -0.2, -0.5)), "R": ((-0.09, 0.2, 0.45), (-0.6, -0.2, -0.5))} if pz == "pe" else None)
    j = b.j
    fur = T.mat("pelo_fur", "#c98a4c", 0.85)
    fm = T.mat("face_kuma", "#c98a4c", 0.85)
    cream = T.mat("creme_fur", "#f2e4c8", 0.85)
    gi = T.mat("quimono_fabric", "#f7f4ee", 0.75)
    gi2 = T.mat("quimono_sombra", "#dcd6ca", 0.75)
    belt = T.mat("faixa", "#1a181c", 0.55)
    nose = T.mat("nariz", "#3a1c12", 0.3, coat=0.6)
    fwd, up, right = frame(j)
    R = T.Matrix((P(-right), P(fwd), P(up))).transposed()
    T.ell(fm, H(j, 0, 0, 0), (0.215, 0.19, 0.195), rot=R)
    dark = T.mat("pelo_escuro_fur", "#6a3720", 0.85)
    for s in (1, -1):
        T.ell(dark, H(j, s * 0.15, -0.02, 0.155), (0.072, 0.045, 0.07), rot=R)
        T.ell(fur, H(j, s * 0.15, 0.008, 0.155), (0.046, 0.02, 0.046), rot=R)
        T.ell(dark, H(j, s * 0.08, 0.15, 0.035), (0.062, 0.03, 0.052), rot=R @ T._rot((0, -s * 25, 0)))   # mancha do olho
        eb = T.mat("olho_brilho", "#0c0a0c", 0.05, coat=1.0)
        T.ell(eb, H(j, s * 0.078, 0.177, 0.035), (0.026, 0.014, 0.03), rot=R @ T._rot((0, -s * 25, 0)))
        T.ball(T.mat("brilho", "#ffffff", 0.2), H(j, s * 0.07, 0.19, 0.047), 0.008, segs=10)
    T.ell(cream, H(j, 0, 0.16, -0.075), (0.09, 0.055, 0.062), rot=R)
    T.ell(nose, H(j, 0, 0.21, -0.05), (0.036, 0.025, 0.027), rot=R)
    T.limb(nose, [H(j, 0, 0.215, -0.075), H(j, 0, 0.212, -0.093)], [0.0055, 0.0055])
    sm = [H(j, x, 0.208 - abs(x) * 0.55, -0.097 + x * x * 10 + x * 0.2) for x in np.linspace(-0.032, 0.032, 6)]
    T.tube(nose, sm, [0.0055] * 6)
    pel, ch = j["pelvis"], j["chest"]
    # quimono: casaco, gola em V com lapelas cruzadas, faixa preta com nó
    T.rbox(gi, P(ch + np.array([0, 0, -0.06])), (0.3, 0.24, 0.3), 0.1, taper=(0.9, 0.92))
    T.ell(cream, P(ch + np.array([0, 0.095, 0.035])), (0.055, 0.03, 0.06))
    for s in (1, -1):
        a = ch + np.array([s * 0.075, 0.1, 0.085])
        bpt = ch + np.array([-s * 0.03, 0.125, -0.12])
        d = Vector(P(bpt - a))
        T.rbox(gi2 if s > 0 else gi, P((a + bpt) / 2 + np.array([0, 0.008 * s, 0])), (0.05, 0.022, d.length), 0.01,
               rot=T.basis(d, (0, 1, 0)))
    wz = float(pel[2] + 0.08)
    T.torus(belt, (float(pel[0]), float(pel[1]), wz), 0.148, 0.026, rot=(0, 0, 0))
    kn = Vector((0.02, float(pel[1]) + 0.15, wz))
    T.rbox(belt, P(kn), (0.07, 0.04, 0.055), 0.015)
    for s in (1, -1):
        T.rbox(belt, P(kn + Vector((s * 0.035, 0.005, -0.065))), (0.04, 0.018, 0.1), 0.008, rot=(0, -s * 18, 0))
    for s, k in ((1, "L"), (-1, "R")):
        sh, el, ha = j["sh" + k], j["el" + k], j["ha" + k]
        cuff = ha - norm(ha - el) * 0.025
        T.cone(gi, P(sh - (el - sh) * 0.2), P(el), 0.07, 0.072)
        T.cone(gi, P(el), P(cuff), 0.072, 0.078)
        T.ball(dark, P(ha + norm(ha - el) * 0.02), 0.058)
        hip, kne, ft = j["hip" + k], j["kn" + k], j["ft" + k]
        T.cone(gi, P(hip + np.array([0, 0, 0.03])), P(kne), 0.08, 0.077)
        T.cone(gi, P(kne), P(ft + np.array([0, 0, 0.035])), 0.077, 0.074)
        fd = (0, 1, 0) if pz == "pe" else P(norm(np.array([0, 1, 0.3])))
        fc_ = Vector(P(ft)) + Vector(fd) * 0.035 - Vector((0, 0, 0.02))
        T.ell(dark, P(fc_), (0.065, 0.09, 0.055), rot=T.basis((0, 0, 1), fd))
        T.ell(cream, P(fc_ + Vector(fd) * 0.06 - Vector((0, 0, 0.0))), (0.04, 0.03, 0.036), rot=T.basis(fd, (0, 0, 1)))
    T.rbox(gi, P(pel + np.array([0, 0, 0.0])), (0.29, 0.23, 0.12), 0.05)
    fc = face(j, "face_kuma", base_color="#c98a4c", eye=[0.0, 5.0, 0.01, 0.01], eye_style=1, lid_angle=0.0,
              lid_cut=1.0, brow=[0.0, 0.0, 0.0, 0], brow_color="#3b1f14", mouth=[-0.3, 0.0, 0.0, 0.0],
              mouth_style=2, blush=[0.13, -0.04, 0.035, 0.0])
    return fc, b


# ============================================================================== DINO (boné amarelo + óculos rosa)
def dino(pz="pe"):
    b = Body(hip_h=0.3, pelvis_w=0.1, torso=0.2, neck=0.02, head_up=0.22, head_fwd=0.05, shoulder_w=0.15,
             shoulder_dz=-0.05, upper=0.09, fore=0.09, thigh=0.11, shin=0.11, foot_h=0.065)
    pose(b, pz, arm_out=35, elbow=40, wide=0.06,
         hands={"L": ((0.27, 0.05, 0.62), (0.5, -0.4, -0.6))} if pz == "pe" else None)
    j = b.j
    sk = T.mat("pele_dino", "#2357c4", 0.5)
    fm = T.mat("face_dino", "#2357c4", 0.5)
    bel = T.mat("barriga", "#45b4ec", 0.55)
    spot = T.mat("manchas", "#86d3f5", 0.5)
    spk = T.mat("espinhos", "#ffd21f", 0.45)
    cap = T.mat("bone", "#ffcf1f", 0.55)
    cap2 = T.mat("bone_escuro", "#f0a810", 0.55)
    pink = T.mat("oculos", "#ff5fa0", 0.3, coat=0.6)
    lens = T.mat("lentes", "#1d1630", 0.05, metal=0.4, coat=1.0)
    claw = T.mat("garras", "#d7f1ff", 0.4)
    fwd, up, right = frame(j)
    hc = Vector(P(j["head"]))
    Fv, Uv = Vector(P(fwd)), Vector(P(up))
    secs = [(-0.2, 0.11, 0.11, 0.02), (-0.13, 0.185, 0.175, 0.02), (0.0, 0.2, 0.185, 0.01), (0.1, 0.185, 0.155, -0.02),
            (0.2, 0.16, 0.115, -0.05), (0.265, 0.12, 0.08, -0.06), (0.295, 0.05, 0.035, -0.065)]
    T.loft(fm, [(P(hc + Fv * y + Uv * z), rx, rz, 2.3) for (y, rx, rz, z) in secs], steps=40, sub=1)
    # boné: copa (meia esfera) + pala + botão + costuras
    cap_c = hc + Uv * 0.03 - Fv * 0.02
    ob = T.ell(cap, P(cap_c), (0.205, 0.2, 0.18), rot=T.Matrix((P(-right), P(fwd), P(up))).transposed())
    T.cut(ob, P(cap_c + Uv * 0.04), P(Uv))
    T.rbox(cap, P(cap_c + Fv * 0.2 + Uv * 0.045), (0.25, 0.17, 0.02), 0.012,
           rot=T.Matrix((P(-right), P(fwd), P(up))).transposed() @ T._rot((-8, 0, 0)))
    T.ball(cap2, P(cap_c + Uv * 0.215), 0.025)
    # óculos de sol rosa: armação, duas lentes e hastes
    gz = 0.05
    T.rbox(pink, H(j, 0, 0.205, gz), (0.3, 0.03, 0.03), 0.012, rot=T.Matrix((P(-right), P(fwd), P(up))).transposed())
    for s in (1, -1):
        T.rbox(pink, H(j, s * 0.075, 0.2, gz - 0.01), (0.13, 0.035, 0.085), 0.03, rot=T.Matrix((P(-right), P(fwd), P(up))).transposed())
        T.rbox(lens, H(j, s * 0.075, 0.214, gz - 0.01), (0.105, 0.02, 0.065), 0.025, rot=T.Matrix((P(-right), P(fwd), P(up))).transposed())
        T.limb(pink, [H(j, s * 0.15, 0.19, gz), H(j, s * 0.2, 0.0, gz + 0.01)], [0.009, 0.009])
    pel, ch = j["pelvis"], j["chest"]
    T.loft(sk, [(P(pel + np.array([0, 0, z])), rx, ry, 2.2) for (z, rx, ry) in
                [(-0.12, 0.08, 0.07), (-0.06, 0.16, 0.14), (0.06, 0.19, 0.165), (0.18, 0.165, 0.14), (0.28, 0.12, 0.11), (0.33, 0.085, 0.085)]],
           axis="z", steps=36)
    T.ell(bel, P(pel + np.array([0, 0.1, 0.08])), (0.125, 0.085, 0.2))
    for z in np.linspace(-0.04, 0.22, 5):
        T.torus(sk if False else T.mat("barriga_risca", "#2f98d6", 0.55), P(pel + np.array([0, 0.155 - abs(z - 0.08) * 0.25, z])), 0.07, 0.006, rot=(90 - 0, 0, 0) if False else T.basis((0, 1, 0)))
    tail = [pel + np.array([0, -0.14, -0.02]), pel + np.array([0, -0.32, -0.08]), pel + np.array([0.09, -0.46, -0.11]),
            pel + np.array([0.2, -0.52, -0.08])]
    if pz != "pe":
        tail = [pel + np.array([0, -0.14, 0.03]), pel + np.array([0.03, -0.28, 0.02]), pel + np.array([0.13, -0.36, 0.06]), pel + np.array([0.24, -0.38, 0.13])]
    T.tube(sk, [P(t) for t in tail], [0.1, 0.075, 0.045, 0.018])
    rng = np.random.default_rng(5)
    for i in range(8):
        a = rng.uniform(0.9, 2.3)
        zz = rng.uniform(0.0, 0.26)
        rr = 0.19 - abs(zz - 0.06) * 0.25
        c = pel + np.array([math.cos(a) * rr, -math.sin(a) * rr * 0.87, zz])
        nrm = Vector((math.cos(a), -math.sin(a), 0))
        T.ell(spot, P(c), (rng.uniform(0.03, 0.045), rng.uniform(0.03, 0.045), 0.012), rot=T.basis(nrm))
    for pt, sz in ((ch + np.array([0, -0.12, 0.08]), 0.1), (pel + np.array([0, -0.17, 0.12]), 0.09),
                   (tail[1] + np.array([0, 0, 0.07]), 0.07), (tail[2] + np.array([0, 0, 0.045]), 0.05)):
        o = Vector((0, -0.55, 1)).normalized()
        T.cone(spk, P(pt), P(Vector(P(pt)) + o * sz), sz * 0.45, sz * 0.08, bevel=0.004)
    for s, k in ((1, "L"), (-1, "R")):
        sh, el, ha = j["sh" + k], j["el" + k], j["ha" + k]
        T.limb(sk, [P(sh), P(el), P(ha)], [0.048, 0.042, 0.04])
        hand(sk, ha, ha - el, 0.04, grip=pz != "pe", claws=claw, fingers=3)
        hip, kne, ft = j["hip" + k], j["kn" + k], j["ft" + k]
        T.limb(sk, [P(hip), P(kne), P(ft + np.array([0, 0, 0.03]))], [0.09, 0.075, 0.065])
        fd = (0, 1, 0) if pz == "pe" else P(norm(np.array([0, 1, 0.3])))
        fc_ = Vector(P(ft)) + Vector(fd) * 0.05 - Vector((0, 0, 0.03))
        T.rbox(sk, P(fc_), (0.13, 0.17, 0.075), 0.035, rot=T.basis((0, 0, 1), fd))
        for t in (-1, 0, 1):
            toe = fc_ + Vector(fd) * 0.085 + Vector((t * 0.04, 0, -0.005))
            T.ball(sk, P(toe), 0.026)
            T.cone(claw, P(toe + Vector(fd) * 0.015), P(toe + Vector(fd) * 0.05 - Vector((0, 0, 0.012))), 0.014, 0.002)
    fc = face(j, "face_dino", base_color="#2357c4", eye=[0.075, 0.05, 0.04, 0.03], eye_style=1, lid_cut=1.0,
              brow=[0, 0, 0, 0], mouth=[-0.075, 0.1, 0.05, 0.15], mouth_style=0, mouth_color="#7a1020",
              blush=[0.14, -0.04, 0.032, 0.75])
    return fc, b


# ============================================================================== GAVIÃO (aviador)
def gaviao(pz="pe"):
    b = Body(hip_h=0.33, pelvis_w=0.08, torso=0.22, neck=0.01, head_up=0.21, head_fwd=0.02, shoulder_w=0.16,
             shoulder_dz=-0.035, upper=0.12, fore=0.11, thigh=0.1, shin=0.13, foot_h=0.05)
    pose(b, pz, arm_out=18, elbow=25, wide=0.05,
         hands={"L": ((0.17, 0.0, 0.37), (0.6, -0.3, 0.0)), "R": ((-0.17, 0.0, 0.37), (-0.6, -0.3, 0.0))} if pz == "pe" else None)
    j = b.j
    fm = T.mat("face_gaviao", "#f6f3ec", 0.65)
    wht = T.mat("penas_brancas", "#f6f3ec", 0.65)
    brn = T.mat("penas_castanhas", "#8a5530", 0.65)
    brn2 = T.mat("penas_escuras", "#5e3a22", 0.65)
    lea = T.mat("cabedal_leather", "#7a4426", 0.45)
    lea2 = T.mat("cabedal_escuro", "#4a2a18", 0.5)
    gold = T.mat("latao", "#d9a32e", 0.25, metal=1.0)
    glass = T.mat("vidro_oculos", "#f2c66a", 0.05, metal=0.5, coat=1.0)
    bk = T.mat("bico", "#ffbe2e", 0.4, coat=0.4)
    bkt = T.mat("bico_ponta", "#3a2a20", 0.35)
    leg = T.mat("pernas", "#f2c03c", 0.5)
    leg2 = T.mat("pernas_aneis", "#d39a22", 0.5)
    claw = T.mat("garras", "#2a2026", 0.3, coat=0.5)
    scarf = T.mat("lenco_fabric", "#d8262c", 0.7)
    fwd, up, right = frame(j)
    R = T.Matrix((P(-right), P(fwd), P(up))).transposed()
    hc, Fv, Uv = Vector(P(j["head"])), Vector(P(fwd)), Vector(P(up))
    T.ell(fm, P(hc), (0.18, 0.175, 0.18), rot=R)
    # capuz de penas castanhas atrás e por cima (a cara fica branca)
    hood = T.ell(brn, P(hc - Fv * 0.014 + Uv * 0.004), (0.187, 0.183, 0.187), rot=R)
    T.cut(hood, P(hc + Fv * 0.04), P((-Fv + Uv * 0.15).normalized()))
    # gorro de aviador em cabedal com abas, e óculos de latão na testa
    cap = T.ell(lea, P(hc + Uv * 0.02 - Fv * 0.01), (0.193, 0.19, 0.18), rot=R)
    T.cut(cap, P(hc + Uv * 0.085), P((Uv + Fv * 0.25).normalized()))
    T.torus(lea2, P(hc + Uv * 0.088 + Fv * 0.02), 0.175, 0.012, rot=T.basis(P((Uv + Fv * 0.25).normalized())))
    for s in (1, -1):
        T.rbox(lea, H(j, s * 0.175, -0.01, -0.03), (0.03, 0.1, 0.13), 0.03, rot=R)
        gc = Vector(H(j, s * 0.062, 0.14, 0.135))
        T.torus(gold, P(gc), 0.044, 0.012, rot=T.basis(P((Fv + Uv * 0.6).normalized())))
        T.cyl(glass, P(gc), 0.036, 0.01, rot=T.basis(P((Fv + Uv * 0.6).normalized())), bevel=0.003)
    T.rbox(lea2, H(j, 0, 0.17, 0.14), (0.05, 0.02, 0.02), 0.006, rot=R)
    # bico em gancho
    T.loft(bk, [(P(hc + Fv * y + Uv * z), rx, rz, 2.2) for (y, rx, rz, z) in
                [(0.13, 0.065, 0.055, -0.02), (0.19, 0.05, 0.042, -0.025), (0.24, 0.028, 0.026, -0.045), (0.258, 0.012, 0.014, -0.075)]],
           steps=24, sub=1)
    T.cone(bkt, H(j, 0, 0.245, -0.05), H(j, 0, 0.262, -0.09), 0.019, 0.003)
    T.ell(bk, H(j, 0, 0.165, -0.065), (0.04, 0.045, 0.016), rot=R)
    pel, ch = j["pelvis"], j["chest"]
    # gola de penas brancas fofa, peito branco às riscas, casaco de cabedal aberto, cinto
    for i in range(14):
        a_ = 2 * math.pi * i / 14
        c = ch + np.array([math.cos(a_) * 0.11, math.sin(a_) * 0.09, 0.105])
        T.ball(wht, P(c), 0.035, segs=14)
    T.rbox(wht, P(ch + np.array([0, 0.03, -0.05])), (0.2, 0.2, 0.3), 0.08)
    for zz in (-0.12, -0.065, -0.01):
        T.rbox(brn, P(ch + np.array([0, 0.13, zz])), (0.08, 0.012, 0.012), 0.005)
    for s in (1, -1):
        T.rbox(lea, P(ch + np.array([s * 0.1, 0.0, -0.05])), (0.14, 0.25, 0.32), 0.06)
        T.rbox(lea2, P(ch + np.array([s * 0.075, 0.12, 0.0])), (0.035, 0.03, 0.2), 0.012, rot=(0, -s * 10, 0))   # lapela
        T.ball(gold, P(ch + np.array([s * 0.07, 0.13, -0.1])), 0.01, segs=10)
    T.rbox(lea, P(ch + np.array([0, -0.06, -0.05])), (0.3, 0.13, 0.32), 0.06)
    T.rbox(lea2, P(pel + np.array([0, 0, 0.07])), (0.31, 0.24, 0.045), 0.02)
    T.rbox(gold, P(pel + np.array([0, 0.125, 0.07])), (0.05, 0.012, 0.035), 0.006)
    T.rbox(brn, P(pel), (0.27, 0.21, 0.12), 0.05)
    # lenço vermelho a voar atrás
    T.rbox(scarf, P(ch + np.array([0.04, -0.14, 0.06])), (0.06, 0.16, 0.015), 0.008, rot=(30, 0, 15))
    for s, k in ((1, "L"), (-1, "R")):
        sh, el, ha = j["sh" + k], j["el" + k], j["ha" + k]
        T.limb(lea, [P(sh), P(el), P(ha - norm(ha - el) * 0.03)], [0.064, 0.058, 0.054])
        T.torus(lea2, P(ha - norm(ha - el) * 0.035), 0.054, 0.01, rot=T.basis(P(ha - el)))
        hand(brn2, ha, ha - el, 0.044, grip=pz != "pe", fingers=3)
        bkd = Vector((s * 0.35, -0.8, -1.0)).normalized()
        for i in range(4):
            root = Vector(P(el + (ha - el) * (i * 0.3)))
            ln = 0.13 + i * 0.02
            T.rbox(brn, P(root + bkd * ln * 0.5), (0.05, 0.018, ln), 0.012, rot=T.basis(bkd, (s, 0, 0)))
            T.rbox(wht, P(root + bkd * ln * 0.92), (0.052, 0.02, ln * 0.2), 0.01, rot=T.basis(bkd, (s, 0, 0)))
        hip, kne, ft = j["hip" + k], j["kn" + k], j["ft" + k]
        T.cone(brn, P(hip + np.array([0, 0, 0.03])), P(kne), 0.085, 0.08)
        for i in range(6):
            a_ = i / 6 * 2 * math.pi + s
            c = Vector(P(kne)) + Vector((math.cos(a_) * 0.065, math.sin(a_) * 0.065, 0.0))
            T.cone(brn2, P(c + Vector((0, 0, 0.03))), P(c + Vector((0, 0, -0.05))), 0.032, 0.004)
        T.cyl(leg, P((kne + ft) / 2), 0.034, float(np.linalg.norm(kne - ft)), rot=T.basis(P(kne - ft)), bevel=0.0)
        for t in np.linspace(0.2, 0.8, 4):
            T.torus(leg2, P(ft + (kne - ft) * t), 0.035, 0.006, rot=T.basis(P(kne - ft)), maj=20, minr=6)
        for ang in (-28, 0, 28):
            r_ = math.radians(ang)
            d = Vector((math.sin(r_), math.cos(r_), -0.15))
            a0 = Vector(P(ft)) - Vector((0, 0, 0.02))
            T.limb(leg, [P(a0), P(a0 + d * 0.09)], [0.026, 0.021])
            T.cone(claw, P(a0 + d * 0.1), P(a0 + d * 0.14 - Vector((0, 0, 0.025))), 0.017, 0.002)
        T.limb(leg, [P(Vector(P(ft)) - Vector((0, 0, 0.02))), P(Vector(P(ft)) + Vector((0, -0.065, -0.03)))], [0.021, 0.017])
    for a in (-1, 0, 1):
        d = Vector((a * 0.35, -1, -0.5 if pz == "pe" else 0.2)).normalized()
        root = Vector(P(pel)) + Vector((a * 0.06, -0.1, 0.02))
        T.rbox(brn, P(root + d * 0.11), (0.065, 0.02, 0.22), 0.012, rot=T.basis(d, (0, 0, 1)))
        T.rbox(wht, P(root + d * 0.205), (0.067, 0.022, 0.04), 0.01, rot=T.basis(d, (0, 0, 1)))
    fc = face(j, "face_gaviao", base_color="#f6f3ec", eye=[0.068, 0.02, 0.034, 0.042], eye_style=1, lid_angle=0.35,
              lid_cut=0.85, brow=[0.008, 0.55, 0.013, 1], brow_color="#4a2a18", mouth=[-0.3, 0.0, 0.0, 0.0],
              mouth_style=2, blush=[0.1, -0.05, 0.03, 0.0])
    return fc, b


# ============================================================================== COXINHA
def coxinha(pz="pe"):
    crust = T.mat("face_coxinha", "#d0822c", 0.7)
    crumb = T.mat("pao", "#ecb565", 0.8)
    crumb2 = T.mat("pao_escuro", "#a8601c", 0.8)
    chick = T.mat("frango", "#f2d9a8", 0.7)
    cat = T.mat("catupiry", "#fdf8ec", 0.3, coat=0.5)
    nap = T.mat("guardanapo_fabric", "#fbfbfa", 0.85)
    leg = T.mat("pernas", "#e8b06a", 0.6)
    glove = T.mat("luvas", "#ffffff", 0.55)
    shoe_m = T.mat("tenis", "#2fb34f", 0.45)
    sole = T.mat("sola", "#f6f4ee", 0.6)
    lace = T.mat("atacadores", "#ffffff", 0.6)
    prof = []
    for t in np.linspace(0, 1, 26):
        z = 0.1 + t * 0.85
        if t < 0.3:
            r = 0.27 * math.sin(math.acos(1 - t / 0.3) * 1.0) if t > 0 else 0.0
            r = 0.27 * math.sqrt(max(0.0, 1 - ((0.3 - t) / 0.3) ** 2))
        else:
            r = 0.27 * (1 - (t - 0.3) / 0.7) ** 1.15 + 0.01
        prof.append((max(r, 0.002), z))
    body = T.lathe(crust, (0, 0, 0), prof, steps=48)
    T._auto_smooth(body, 80)
    # bico um bocadinho torto
    for v in body.data.vertices:
        if v.co.z > 0.6:
            k = (v.co.z - 0.6) / 0.35
            v.co.x += 0.06 * k * k
            v.co.y -= 0.04 * k * k
    rng = np.random.default_rng(7)
    for i in range(110):
        z = rng.uniform(0.32, 0.9)
        t = (z - 0.1) / 0.85
        r = 0.27 * (1 - (t - 0.3) / 0.7) ** 1.15 + 0.01 if t >= 0.3 else 0.27
        a = rng.uniform(0, 2 * math.pi)
        if -1.2 < a - math.pi / 2 < 1.2 and 0.38 < z < 0.66:
            continue   # deixa a cara livre
        if z > 0.8:
            continue   # dentada no bico
        kx = 0.06 * max(0.0, (z - 0.6) / 0.35) ** 2
        c = (math.cos(a) * r + kx, math.sin(a) * r - kx * 0.66, z)
        T.ell(crumb if i % 3 else crumb2, c, (0.014, 0.014, 0.009), rot=T.basis((math.cos(a), math.sin(a), 0.2)), segs=8)
    # dentada no bico: corte inclinado, frango à vista e catupiry a escorrer pela frente
    T.cut(body, (0, 0, 0.82), (0.25, -0.35, -1.0), keep_above=True)
    nb = Vector((0.25, -0.35, -1.0)).normalized() * -1
    T.cyl(chick, P(Vector((0, 0, 0.822))), 0.068, 0.012, rot=T.basis(P(nb)), bevel=0.004)
    T.ell(cat, (0.0, 0.02, 0.84), (0.05, 0.05, 0.022), rot=T.basis(P(nb)))
    T.limb(cat, [(0.0, 0.055, 0.835), (0.0, 0.075, 0.79), (0.0, 0.082, 0.76)], [0.02, 0.016, 0.013])
    T.ball(cat, (0.0, 0.083, 0.752), 0.016)
    # guardanapo com folhos
    import bmesh as _bm
    bm = _bm.new()
    steps = 72
    rings = []
    for (r0, z0, amp) in ((0.2, 0.09, 0.0), (0.285, 0.18, 0.0), (0.3, 0.27, 0.025), (0.31, 0.3, 0.035)):
        ring = []
        for i in range(steps):
            a = 2 * math.pi * i / steps
            w = math.sin(a * 12)
            ring.append(bm.verts.new(((r0 + 0.012 * w * (amp > 0)) * math.cos(a), (r0 + 0.012 * w * (amp > 0)) * math.sin(a), z0 + amp * w)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(steps):
            bm.faces.new((rings[k][i], rings[k][(i + 1) % steps], rings[k + 1][(i + 1) % steps], rings[k + 1][i]))
    _bm.ops.recalc_face_normals(bm, faces=bm.faces)
    me = T.bpy.data.meshes.new("nap")
    bm.to_mesh(me)
    bm.free()
    nob = T.bpy.data.objects.new("nap", me)
    T.bpy.context.collection.objects.link(nob)
    sv = nob.modifiers.new("so", "SOLIDIFY")
    sv.thickness = 0.008
    T._apply_mods(nob)
    T._finish(nob, nap)
    for s in (1, -1):
        sh = Vector((s * 0.25, 0.02, 0.45))
        el = sh + Vector((s * 0.1, 0.03, -0.03))
        ha = el + (Vector((s * 0.03, 0.03, 0.11)) if s > 0 else Vector((s * 0.05, 0.07, -0.07)))
        T.limb(leg, [P(sh), P(el), P(ha)], [0.03, 0.028, 0.027])
        T.cyl(glove, P(ha - (ha - el).normalized() * 0.01), 0.042, 0.035, rot=T.basis(ha - el))
        hand(glove, P(ha), P(ha - el), 0.046, grip=False)
        hip = Vector((s * 0.09, 0.0, 0.14))
        ft = Vector((s * 0.11, 0.02, 0.09))
        T.limb(leg, [P(hip), P(ft)], [0.034, 0.03])
        shoe(shoe_m, sole, P(ft), (0, 1, 0), 0.06, lace)
    jj = {"head": np.array([0, 0.0, 0.53], np.float32), "neck": np.array([0, 0.0, 0.2], np.float32)}
    fc = face(jj, "face_coxinha", base_color="#d0822c", eye=[0.08, 0.0, 0.055, 0.066], eye_style=0, lid_cut=1.0,
              look=[0.0, 0.0], pupil=0.62, iris_color="#2a1810", brow=[0.028, -0.2, 0.012, 1], brow_color="#6a3510",
              mouth=[-0.115, 0.065, 0.05, 0.0], mouth_style=0, mouth_color="#6a1420", blush=[0.14, -0.075, 0.036, 0.75])
    return fc, None


BUILDERS = {"kuma": kuma, "dino": dino, "gaviao": gaviao, "coxinha": coxinha, "cria": cria}
