"""Karts esculpidos por SDF. Z para cima, +Y para a frente, origem no chão entre os eixos.
Cada kart tem um lugar de piloto (SEATS): banco, volante e pedais. As rodas são malhas próprias para poderem rodar."""
from __future__ import annotations

import json
import os

import numpy as np

from rig import norm
from sdf import (V, Model, basis_from, capsule, chain, cylinder, ellipsoid, inter, offset, rbox, rot_euler, shell,
                 sphere, torus, union, wave_noise, worley)

SEATS = {
    "rabelo": dict(seat=(0, -0.45, 0.66), grip=(0, 0.1, 0.99), grip_half=0.15, grip_axis=(1, 0, 0),
                   pedal_y=0.5, pedal_z=0.62, lean=4.0),
    "banana": dict(seat=(0, -0.32, 0.44), grip=(0, 0.06, 0.74), grip_half=0.12, grip_axis=(1, 0, 0),
                   pedal_y=0.62, pedal_z=0.36, lean=10.0),
    "nave": dict(seat=(0, -0.3, 0.52), grip=(0, 0.04, 0.78), grip_half=0.14, grip_axis=(1, 0, 0),
                 pedal_y=0.66, pedal_z=0.42, lean=12.0),
}
PILOT = {"rabelo": "kuma", "banana": "cria", "nave": "gaviao"}
XB = basis_from(V(1, 0, 0), V(0, 0, 1))   # eixo local Z = mundo X (rodas)


def pilot_seat(kart):
    p = f"build/sdf/{PILOT[kart]}_{kart}.seat.json"
    if os.path.exists(p):
        return V(json.load(open(p))["seat"])
    return V(SEATS[kart]["seat"])


def wheel(m: Model, tag, c, R, half_w, rim_r, tyre="pneu", rim="jante", hub="cubo", spokes=5, tread=24):
    """Pneu com rasto em blocos + jante com raios + cubo. Cada roda é uma malha própria (etiquetas com tag)."""
    c = V(c)
    t_l, r_l, h_l = f"{tyre}_{tag}", f"{rim}_{tag}", f"{hub}_{tag}"
    m.mat_of.update({t_l: tyre, r_l: rim, h_l: hub})
    body = cylinder(c, R, half_w, half_w * 0.75, XB)
    hole = cylinder(c, rim_r, half_w + 0.05, 0.0, XB)
    m.add(t_l, body).sub(t_l, hole, k=0.01)

    def grooves(P):
        q = (P - c) @ XB
        a = np.arctan2(q[:, 1], q[:, 0])
        rr = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2)
        g = np.abs(((a / (2 * np.pi)) * tread + 0.5 * (q[:, 2] > 0)) % 1.0 - 0.5) / tread * 2 * np.pi * R - 0.012
        return np.maximum(g, (R - 0.016) - rr)
    m.sub(t_l, grooves, k=0.004)
    # sulco a meio do pneu
    m.sub(t_l, inter(lambda P: np.abs(((P - c) @ XB)[:, 2]) - 0.006,
                     lambda P: (R - 0.012) - np.sqrt(((P - c) @ XB)[:, 0] ** 2 + ((P - c) @ XB)[:, 1] ** 2)), k=0.003)
    rimf = cylinder(c, rim_r + 0.006, half_w * 0.72, 0.012, XB)
    dish = cylinder(c + XB[:, 2] * np.sign(c[0]) * half_w * 0.55, rim_r * 0.82, half_w * 0.4, 0.02, XB)
    m.add(r_l, rimf).sub(r_l, dish, k=0.01)
    for i in range(spokes):
        a = 2 * np.pi * i / spokes
        d = XB[:, 0] * np.cos(a) + XB[:, 1] * np.sin(a)
        side = c + XB[:, 2] * np.sign(c[0]) * half_w * 0.35
        m.add(r_l, capsule(side + d * rim_r * 0.25, side + d * rim_r * 0.85, 0.017, 0.013), k=0.012)
    m.add(h_l, cylinder(c + XB[:, 2] * np.sign(c[0]) * half_w * 0.45, rim_r * 0.28, 0.02, 0.012, XB))


def kart_frame(m, mat, front_y, rear_y, track_f, track_r, axle_z_f, axle_z_r):
    """Chassis tubular por baixo: eixos, travessas e suportes (ligam rodas ao corpo, nada a flutuar)."""
    m.add(mat, capsule((-track_f + 0.08, front_y, axle_z_f), (track_f - 0.08, front_y, axle_z_f), 0.028))
    m.add(mat, capsule((-track_r + 0.1, rear_y, axle_z_r), (track_r - 0.1, rear_y, axle_z_r), 0.032))
    for s in (1, -1):
        m.add(mat, capsule((s * 0.3, rear_y, axle_z_r), (s * 0.28, front_y, axle_z_f), 0.026), k=0.02)


def steering(m, mat, c, axis, R=0.14, column_to=None, kind="kart"):
    c, ax = V(c), norm(axis)
    B = basis_from(ax)
    if kind == "kart":
        m.add(mat, torus(c, R, 0.022, B))
        for a in (0, 2.2, 4.1):
            d = B[:, 0] * np.cos(a) + B[:, 1] * np.sin(a)
            m.add(mat, capsule(c, c + d * R, 0.016), k=0.01)
        m.add(mat, cylinder(c, 0.04, 0.02, 0.01, B), k=0.01)
    if column_to is not None:
        m.add(mat, capsule(c, column_to, 0.022), k=0.01)


# ============================================================================== BARCO RABELO
def rabelo(_pose=None):
    m = Model("rabelo")
    seat = pilot_seat("rabelo")
    wood, dark, tar, sail, rope, iron, leather, gold = ("casco_wood", "tabuado_wood", "breu", "vela_fabric", "corda",
                                                         "ferro", "assento_leather", "dourado")
    L = 1.2

    def hull(P):
        t = np.clip(P[:, 1] / L, -1.2, 1.2)
        W = 0.6 * np.sqrt(np.clip(1.0 - np.abs(t) ** 3.2, 0.0, 1.0)) + 0.02
        zb = 0.24 + 0.28 * np.abs(t) ** 5
        zt = 0.7 + 0.45 * np.clip(np.abs(t) - 0.62, 0, None) ** 2 / 0.14
        frac = np.clip((P[:, 2] - zb) / 0.22, 0.0, 1.0)
        wz = W * (0.55 + 0.45 * np.sqrt(frac))
        d = np.maximum.reduce([np.abs(P[:, 0]) - wz, zb - P[:, 2], P[:, 2] - zt, np.abs(P[:, 1]) - L * 1.02])
        return d / 1.6
    inner = lambda P: hull(P + V(0, 0, 0.0)) + 0.035
    m.add(wood, hull)
    # convés aberto onde vai o piloto (cockpit) e onde ficam as pipas
    pit = inter(inner, lambda P: P[:, 2] - 0.72, 0.0)
    pit = inter(lambda P: -(P[:, 2] - 0.55), pit)
    m.sub(wood, inter(inner, lambda P: np.abs(P[:, 1] - (-0.15)) - 0.78, 0.04), k=0.02)
    m.add(dark, inter(inner, lambda P: (P[:, 2] - 0.5), 0.0))   # soalho de tábuas
    # tábuas horizontais (fiadas) no costado e alcatrão por baixo
    m.sub(wood, inter(lambda P: np.abs(((P[:, 2] - 0.24) * 12.0) % 1.0 - 0.5) / 12.0 - 0.003,
                      lambda P: -hull(P) * 1.6 - 0.006), k=0.002)
    m.add(tar, inter(offset(hull, 0.002), lambda P: P[:, 2] - 0.33, 0.004))
    # borda (alcatrate) escura a toda a volta
    m.add(dark, inter(shell(hull, 0.022), lambda P: np.abs(P[:, 2] - (0.7 + 0.45 * np.clip(np.abs(P[:, 1] / L) - 0.62, 0, None) ** 2 / 0.14)) - 0.03, 0.006))
    # proa alta e curva e popa com plataforma do arrais
    m.add(dark, chain([V(0, 1.12, 0.55), V(0, 1.24, 0.9), V(0, 1.2, 1.18), V(0, 1.1, 1.28)], [0.055, 0.05, 0.045, 0.04]), k=0.03)
    plat = V(0, -0.98, 1.0)
    m.add(dark, rbox(plat, (0.32, 0.2, 0.025), 0.01))
    for s in (1, -1):
        m.add(dark, capsule(plat + V(s * 0.28, 0.15, -0.02), V(s * 0.3, -0.85, 0.6), 0.03), k=0.01)
        m.add(dark, capsule(plat + V(s * 0.28, -0.15, -0.02), V(s * 0.24, -1.1, 0.7), 0.03), k=0.01)
    # espadela: o remo-leme comprido do rabelo, a sair da popa para trás
    piv = plat + V(0, -0.1, 0.1)
    m.add(dark, chain([piv + V(0, 0.55, 0.32), piv, V(0, -1.95, 0.42)], [0.035, 0.04, 0.035]), k=0.02)
    m.add(dark, rbox(V(0, -2.05, 0.36), (0.03, 0.22, 0.14), 0.02, rot_euler(-18, 0, 0)), k=0.02)
    m.add(iron, torus(piv, 0.05, 0.012, basis_from(V(1, 0, 0))))
    # mastro com a vela quadrada enrolada na verga (não tapa a estrada)
    mast = V(0, 0.62, 0.6)
    m.add(dark, capsule(mast, mast + V(0, 0, 1.25), 0.04, 0.03))
    yard = mast + V(0, 0, 1.1)
    m.add(dark, capsule(yard - V(0.55, 0, 0), yard + V(0.55, 0, 0), 0.025))
    roll = union(*[ellipsoid(yard + V(x, 0.0, -0.05 - 0.01 * np.cos(x * 9)), (0.12, 0.07, 0.075)) for x in np.linspace(-0.45, 0.45, 7)], k=0.05)
    m.add(sail, roll)
    for x in (-0.3, 0.0, 0.3):
        m.add(rope, torus(yard + V(x, 0, -0.05), 0.075, 0.009, basis_from(V(1, 0, 0))), k=0.0)
    for s in (1, -1):
        m.add(rope, capsule(mast + V(0, 0, 1.2), V(s * 0.52, 0.55, 0.72), 0.007))
    # duas pipas de vinho do Porto deitadas na popa, com aros de ferro
    for s in (1, -1):
        c = V(s * 0.27, -0.72, 0.72)
        Bb = basis_from(V(1, 0, 0))
        barrel = inter(ellipsoid(c, (0.2, 0.17, 0.17), None), lambda P, c=c: np.abs(P[:, 0] - c[0]) - 0.16, 0.02)
        m.add(wood, barrel)
        for dx in (-0.11, -0.04, 0.04, 0.11):
            m.add(iron, torus(c + V(dx, 0, 0), 0.165 * np.sqrt(1 - (dx / 0.2) ** 2) + 0.004, 0.008, Bb))
    # rolo de corda no convés da frente
    m.add(rope, union(*[torus(V(0.18, 0.62, 0.55 + 0.016 * i), 0.09 - 0.008 * i, 0.012) for i in range(4)]))
    # banco do arrais (couro) e leme de navio de raios como volante
    st = SEATS["rabelo"]
    m.add(leather, rbox(seat + V(0, -0.02, -0.06), (0.17, 0.15, 0.05), 0.04))
    m.add(leather, rbox(seat + V(0, -0.2, 0.15), (0.17, 0.05, 0.2), 0.04, rot_euler(-10, 0, 0)), k=0.01)
    m.add(dark, rbox(seat + V(0, -0.02, -0.12), (0.2, 0.18, 0.04), 0.01))
    wc = V(0, 0.1, 0.92)
    ax = norm(V(0, -1.0, 0.25))
    B = basis_from(ax)
    m.add(gold, torus(wc, 0.19, 0.02, B))
    m.add(gold, cylinder(wc, 0.045, 0.03, 0.012, B), k=0.01)
    for i in range(8):
        a = 2 * np.pi * i / 8
        d = B[:, 0] * np.cos(a) + B[:, 1] * np.sin(a)
        m.add(dark, chain([wc, wc + d * 0.19, wc + d * 0.29], [0.014, 0.016, 0.018]), k=0.008)
    m.add(dark, capsule(wc, V(0, 0.35, 0.55), 0.035), k=0.01)
    # rodas com jantes de madeira
    kart_frame(m, iron, 0.78, -0.72, 0.62, 0.66, 0.27, 0.3)
    for tag, c, R in (("fe", (0.66, 0.78, 0.27), 0.27), ("fd", (-0.66, 0.78, 0.27), 0.27),
                      ("te", (0.7, -0.72, 0.3), 0.3), ("td", (-0.7, -0.72, 0.3), 0.3)):
        wheel(m, tag, c, R, 0.12, R * 0.6, rim="jante_wood", hub="cubo_ferro", spokes=6)
    mats = {wood: dict(color="#9a5a2e", rough=0.7), dark: dict(color="#5a3018", rough=0.7),
            tar: dict(color="#241612", rough=0.4, coat=0.5), sail: dict(color="#efe4c8", rough=0.9),
            rope: dict(color="#b8955a", rough=0.9), iron: dict(color="#3a3a40", rough=0.45, metal=0.8),
            leather: dict(color="#7a2a18", rough=0.5), gold: dict(color="#d8b070", rough=0.3, metal=1.0),
            "pneu": dict(color="#1c1c20", rough=0.85), "jante_wood": dict(color="#d8b070", rough=0.6),
            "cubo_ferro": dict(color="#2a2a30", rough=0.4, metal=0.9)}
    return m, [], mats, (V(-0.95, -2.35, -0.02), V(0.95, 1.45, 2.0))


# ============================================================================== BANANA
def banana(_pose=None):
    m = Model("banana")
    seat = pilot_seat("banana")
    peel, flesh, tipm, spot, chrome = "casca", "polpa", "pe_banana", "manchas_banana", "cromado"
    ys = np.linspace(-1.15, 1.2, 19)
    zc = lambda y: 0.4 + 0.5 * np.abs(y / 1.15) ** 3.2 + 0.03 * (y / 1.15)
    rr = lambda y: 0.37 * (1 - np.abs(y / 1.25) ** 2.2) ** 0.75 + 0.035
    pts = [V(0, y, zc(y)) for y in ys]
    body = chain(pts, [rr(y) for y in ys], k=0.12)
    # arestas da banana (5 faces) e cockpit descascado por cima
    def ridged(P):
        y = np.clip(P[:, 1], -1.15, 1.2)
        a = np.arctan2(P[:, 0], P[:, 2] - zc(y))
        return body(P) - 0.007 * np.abs(np.cos(2.5 * a))
    m.add(peel, ridged)
    m.sub(peel, inter(lambda P: (zc(np.clip(P[:, 1], -1.15, 1.2)) + 0.03) - P[:, 2],
                      lambda P: np.abs(P[:, 1] + 0.15) - 0.72, 0.06), k=0.03)
    m.add(flesh, inter(offset(body, -0.012), lambda P: P[:, 2] - (zc(np.clip(P[:, 1], -1.15, 1.2)) + 0.05), 0.0))
    m.sub(flesh, inter(inter(offset(body, -0.06), lambda P: (zc(np.clip(P[:, 1], -1.15, 1.2)) - 0.02) - P[:, 2]),
                       lambda P: np.abs(P[:, 1] + 0.15) - 0.62, 0.04), k=0.04)
    # tiras da casca a cair dos lados por cima das rodas (guarda-lamas): amarelas por fora, polpa por dentro
    for s in (1, -1):
        for yc, ln in ((0.78, 0.36), (-0.74, 0.4)):
            top = V(s * 0.28, yc, zc(yc) + 0.2)
            mid = V(s * 0.62, yc, zc(yc) + 0.16)
            end = V(s * 0.8, yc, zc(yc) - ln * 0.45)
            def seg(a, b):
                d = b - a
                n = norm(np.cross(d, V(0, 1, 0)))
                return rbox((a + b) / 2, (np.linalg.norm(d) / 2 + 0.02, 0.2, 0.014), 0.01, np.stack([norm(d), V(0, 1, 0), n], 1))
            strip = union(seg(top, mid), seg(mid, end), k=0.05)
            m.add(peel, strip, k=0.04)
            m.add(tipm, inter(offset(strip, 0.002), sphere(end, 0.06), 0.004))
    # pé da banana à frente (castanho-esverdeado) e ponta escura atrás
    m.add(tipm, chain([pts[-1] + V(0, -0.05, 0), pts[-1] + V(0, 0.12, 0.06), pts[-1] + V(0, 0.2, 0.15)], [0.07, 0.06, 0.07]), k=0.04)
    m.add(tipm, sphere(pts[0] + V(0, -0.02, 0), 0.07), k=0.04)
    rng = np.random.default_rng(9)
    for i in range(26):
        y = rng.uniform(-1.0, 1.05)
        a = rng.uniform(1.35, 2.6) * rng.choice([-1, 1])
        c = V(np.sin(a) * rr(y), y, zc(y) + np.cos(a) * rr(y) * 0.95)
        m.add(spot, patch(body, sphere(c, rng.uniform(0.012, 0.03))))
    # escapes cromados atrás, banco de polpa, volante e chassis
    for s in (1, -1):
        m.add(chrome, chain([V(s * 0.16, -0.95, 0.42), V(s * 0.2, -1.22, 0.5)], [0.045, 0.05]), k=0.02)
        m.sub(chrome, capsule(V(s * 0.2, -1.12, 0.48), V(s * 0.2, -1.3, 0.52), 0.032), k=0.005)
    m.add(flesh, rbox(seat + V(0, -0.03, -0.03), (0.16, 0.16, 0.05), 0.045))
    m.add(flesh, rbox(seat + V(0, -0.2, 0.17), (0.16, 0.05, 0.2), 0.045, rot_euler(-14, 0, 0)), k=0.02)
    st = SEATS["banana"]
    steering(m, "volante", st["grip"], V(0, -1, 0.75), 0.14, column_to=V(0, 0.5, 0.36))
    kart_frame(m, "chassis", 0.8, -0.74, 0.6, 0.64, 0.26, 0.29)
    for tag, c, R in (("fe", (0.64, 0.8, 0.26), 0.26), ("fd", (-0.64, 0.8, 0.26), 0.26),
                      ("te", (0.68, -0.74, 0.29), 0.29), ("td", (-0.68, -0.74, 0.29), 0.29)):
        wheel(m, tag, c, R, 0.12, R * 0.58, rim="jante_ouro", spokes=5)
    mats = {peel: dict(color="#ffd21f", rough=0.35, coat=0.6), flesh: dict(color="#f6eccb", rough=0.6),
            tipm: dict(color="#5a4214", rough=0.6), spot: dict(color="#7a3e1e", rough=0.5),
            chrome: dict(color="#e8eaee", rough=0.12, metal=1.0), "volante": dict(color="#2b2a30", rough=0.4),
            "chassis": dict(color="#3a3a40", rough=0.4, metal=0.8), "pneu": dict(color="#1c1c20", rough=0.85),
            "jante_ouro": dict(color="#f0b93a", rough=0.25, metal=1.0), "cubo": dict(color="#7a3e1e", rough=0.4)}
    return m, [], mats, (V(-1.0, -1.45, -0.02), V(1.0, 1.55, 1.0))


def patch(base_f, region_f, lift=0.003):
    return inter(offset(base_f, lift), region_f, 0.004)


# ============================================================================== NAVE HOVER
def nave(_pose=None):
    m = Model("nave")
    seat = pilot_seat("nave")
    white, blue, dark, glow, glass, metal = "casco_branco", "riscas_azuis", "cinza_escuro", "brilho_glow", "vidro", "metal"
    fus = union(ellipsoid(V(0, -0.05, 0.5), (0.46, 1.15, 0.27)),
                ellipsoid(V(0, 0.75, 0.42), (0.3, 0.55, 0.16)), k=0.12)
    pods = union(*[ellipsoid(V(s * 0.66, 0.0, 0.36), (0.2, 0.95, 0.14)) for s in (1, -1)], k=0.0)
    wings = union(*[rbox(V(s * 0.42, -0.05, 0.42), (0.26, 0.55, 0.05), 0.04) for s in (1, -1)])
    body = union(fus, pods, wings, k=0.1)
    m.add(white, body)
    # cockpit aberto, linhas de painel, riscas azuis e barriga escura
    m.sub(white, inter(ellipsoid(seat + V(0, 0.1, 0.25), (0.26, 0.48, 0.32)), lambda P: 0.5 - P[:, 2] + 0.0 * P[:, 1], 0.05), k=0.04)
    for y in (-0.7, 0.35, 0.95):
        m.sub(white, inter(lambda P, y=y: np.abs(P[:, 1] - y) - 0.004, lambda P: -body(P) - 0.006), k=0.002)
    m.add(blue, inter(offset(body, 0.003), lambda P: np.abs(P[:, 2] - (0.47 - 0.05 * P[:, 1])) - 0.03, 0.004))
    m.add(dark, inter(offset(body, 0.002), lambda P: P[:, 2] - 0.3, 0.004))
    m.add(dark, inter(ellipsoid(seat + V(0, 0.05, 0.05), (0.24, 0.42, 0.14)), lambda P: P[:, 2] - (seat[2] - 0.05), 0.02))
    # para-brisas e barbatanas
    m.add(glass, inter(shell(ellipsoid(V(0, 0.32, 0.62), (0.28, 0.34, 0.26)), 0.008),
                       inter(lambda P: 0.56 - P[:, 2], lambda P: P[:, 1] - 0.18) if False else
                       inter(lambda P: P[:, 2] - 0.98, inter(lambda P: 0.56 - P[:, 2], lambda P: 0.22 - P[:, 1])), 0.004))
    for s in (1, -1):
        fin = rbox(V(s * 0.62, -0.72, 0.62), (0.025, 0.22, 0.2), 0.02, rot_euler(-28, 0, 0))
        m.add(white, fin, k=0.03)
        m.add(blue, inter(offset(fin, 0.002), lambda P: P[:, 2] - 0.74, 0.004))
    # almofadas de levitação (4) e motores traseiros com anel a brilhar
    for s in (1, -1):
        for y in (0.6, -0.6):
            c = V(s * 0.66, y, 0.2)
            m.add(dark, cylinder(c, 0.17, 0.05, 0.02), k=0.03)
            m.add(glow, cylinder(c - V(0, 0, 0.035), 0.12, 0.02, 0.01))
            m.add(metal, torus(c - V(0, 0, 0.04), 0.145, 0.012))
        th = V(s * 0.24, -1.2, 0.5)
        Bt = basis_from(V(0, 1, 0))
        m.add(metal, cylinder(th, 0.12, 0.13, 0.02, Bt), k=0.04)
        m.sub(metal, cylinder(th - V(0, 0.08, 0), 0.085, 0.12, 0.0, Bt), k=0.01)
        m.add(glow, cylinder(th - V(0, 0.02, 0), 0.08, 0.02, 0.0, Bt))
    m.add(dark, rbox(seat + V(0, -0.02, -0.04), (0.16, 0.16, 0.05), 0.04))
    m.add(dark, rbox(seat + V(0, -0.2, 0.18), (0.16, 0.05, 0.22), 0.04, rot_euler(-16, 0, 0)), k=0.02)
    # manche em U (yoke) com pegas
    st = SEATS["nave"]
    gc = V(st["grip"])
    m.add(dark, chain([gc + V(-0.14, 0, 0.0), gc + V(-0.14, 0.0, -0.06), gc + V(0.14, 0, -0.06), gc + V(0.14, 0, 0.0)],
                      [0.022, 0.02, 0.02, 0.022]))
    m.add(dark, capsule(gc - V(0, -0.02, 0.06), V(0, 0.55, 0.46), 0.025), k=0.01)
    m.add(glow, sphere(gc - V(0, 0.01, 0.06), 0.015))
    mats = {white: dict(color="#eef2f6", rough=0.22, coat=0.9), blue: dict(color="#3a8aff", rough=0.25, coat=0.8),
            dark: dict(color="#1a1c26", rough=0.45), glow: dict(color="#40c8ff", rough=0.3, emit=6.0),
            glass: dict(color="#9fd8ff", rough=0.05), metal: dict(color="#9aa2b0", rough=0.25, metal=1.0)}
    return m, [], mats, (V(-1.0, -1.45, -0.02), V(1.0, 1.35, 1.15))


BUILDERS = {"rabelo": rabelo, "banana": banana, "nave": nave}
